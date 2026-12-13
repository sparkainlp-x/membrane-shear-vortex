# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Shear-vortex membrane v0.3.0 — island boundary map + resonance.

Batched grid runner for the v0.2.0 inertial model (shear2.py):
many (m, Delta, gamma) points x trials integrated in one batch
with per-batch-element parameters, vortex counts recorded on
the fly. Dynamics and integrator identical to shear2.run_batch
(classical RK4, dt=0.05, eta=0); batching only vectorizes.
Equivalence to run_batch is tested in test_shear3.py (same
initial jitter -> identical counts).

Also: deterministic perturbation growth scan batched over
(m, Delta, mode) points, same protocol as shear2.growth_run
(x-uniform base state + interface perturbation, eta=0).

Classical toy only. "Solar wind", "filament", "heliosphere",
"Kelvin-Helmholtz" are analogies for frequency shear and phase
winding at an interface. No claims about real heliophysics or
plasma.
"""

import numpy as np

import shear
import shear2
from shear import LX, LY, K_BASE, SIG0, wrap

DT3 = 0.05


def _force_grid(th, om, K=K_BASE):
    """th: (B, LY, LX); om: (B, LY, 1) broadcast over x."""
    dx = np.sin(np.roll(th, 1, 2) - th) + np.sin(np.roll(th, -1, 2) - th)
    up = np.zeros_like(th)
    dn = np.zeros_like(th)
    up[:, 1:] = np.sin(th[:, :-1] - th[:, 1:])
    dn[:, :-1] = np.sin(th[:, 1:] - th[:, :-1])
    return om + K * (dx + up + dn)


def _omega_rows(delta):
    """(LY,) natural frequencies for scalar or (B,) delta -> (B, LY)."""
    delta = np.atleast_1d(np.asarray(delta, float))
    sign = np.where(np.arange(LY) < LY // 2, -0.5, 0.5)
    return delta[:, None] * sign[None, :]


def vort_counts(th):
    """Plaquette winding count per batch element. th (B, LY, LX)."""
    a, b = th[:, :-1], np.roll(th[:, :-1], -1, axis=2)
    c, d = np.roll(th[:, 1:], -1, axis=2), th[:, 1:]
    w = (wrap(b - a) + wrap(c - b) + wrap(d - c) + wrap(a - d)) \
        / (2 * np.pi)
    return np.sum(np.abs(np.round(w)), axis=(1, 2))


def run_grid(rng, points, trials=8, T=120.0, dt=DT3, record_from=40.0,
             rec_every=0.5, sig0=SIG0, chunk=512, th0=None):
    """Jitter-IC island-map points at eta=0.

    points: list of (m, delta, gamma). Returns vort_mean and
    vort_sd over trials per point (mean over recorded frames
    first, as v0.2.0), plus per-trial means. Initial jitter
    drawn from rng in point-major order unless th0 given
    (th0: (len(points)*trials, LY, LX), for equivalence tests).
    """
    P = len(points)
    B = P * trials
    ms = np.repeat([p[0] for p in points], trials)
    ds = np.repeat([p[1] for p in points], trials)
    gs = np.repeat([p[2] for p in points], trials)
    om_all = _omega_rows(ds)[:, :, None]          # (B, LY, 1)
    if th0 is None:
        th_all = rng.normal(0, sig0, (B, LY, LX))
    else:
        th_all = np.array(th0, float)
    nsteps = int(round(T / dt))
    rec_steps = set()
    for s in range(nsteps):
        t = (s + 1) * dt
        if t >= record_from and abs(t / rec_every
                                     - round(t / rec_every)) \
                < dt / rec_every / 2:
            rec_steps.add(s)
    counts = np.zeros((B, len(rec_steps)))
    for lo in range(0, B, chunk):
        hi = min(B, lo + chunk)
        th = th_all[lo:hi].copy()
        v = np.zeros_like(th)
        om = om_all[lo:hi]
        inv_m = (1.0 / ms[lo:hi])[:, None, None]
        gam = gs[lo:hi][:, None, None]
        fi = 0
        for s in range(nsteps):
            def deriv(th_, v_):
                return v_, (_force_grid(th_, om) - gam * v_) * inv_m
            k1t, k1v = deriv(th, v)
            k2t, k2v = deriv(th + 0.5 * dt * k1t, v + 0.5 * dt * k1v)
            k3t, k3v = deriv(th + 0.5 * dt * k2t, v + 0.5 * dt * k2v)
            k4t, k4v = deriv(th + dt * k3t, v + dt * k3v)
            th = th + dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
            v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
            if s in rec_steps:
                counts[lo:hi, fi] = vort_counts(th)
                fi += 1
    per_trial = counts.mean(axis=1).reshape(P, trials)
    return {"vort_mean": per_trial.mean(axis=1),
            "vort_sd": per_trial.std(axis=1),
            "per_trial": per_trial,
            "n_frames": len(rec_steps)}


def _base_states(deltas, ms, gammas, T_prep=200.0, dt=DT3):
    """Batched x-uniform base states (1D row dynamics), as
    shear2.uniform_base_state per point. Returns rows, vrows
    each (B, LY)."""
    om = _omega_rows(deltas)                       # (B, LY)
    th = np.zeros_like(om)
    v = np.zeros_like(om)
    inv_m = (1.0 / np.asarray(ms, float))[:, None]
    gam = np.asarray(gammas, float)[:, None]

    def deriv(th_, v_):
        f = om.copy()
        f[:, 1:] += K_BASE * np.sin(th_[:, :-1] - th_[:, 1:])
        f[:, :-1] += K_BASE * np.sin(th_[:, 1:] - th_[:, :-1])
        return v_, (f - gam * v_) * inv_m

    for _ in range(int(round(T_prep / dt))):
        k1t, k1v = deriv(th, v)
        k2t, k2v = deriv(th + 0.5 * dt * k1t, v + 0.5 * dt * k1v)
        k3t, k3v = deriv(th + 0.5 * dt * k2t, v + 0.5 * dt * k2v)
        k4t, k4v = deriv(th + dt * k3t, v + dt * k3v)
        th = th + dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
        v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
    return th, v


def growth_scan(points, amp=0.01, T=80.0, dt=DT3, rec_every=0.25,
                chunk=256):
    """Deterministic perturbation growth, batched.

    points: list of (m, delta, gamma, mode). Same protocol as
    shear2.growth_run. Returns per point: ampmax, t_cross
    (first time rolling-max envelope of jump-mode amplitude
    reaches 0.2 = 20x amp for amp=0.01; None if never),
    vortmax, envelope growth rate (shear2.fit_growth_rate).
    """
    P = len(points)
    ms = np.array([p[0] for p in points], float)
    ds = np.array([p[1] for p in points], float)
    gs = np.array([p[2] for p in points], float)
    modes = [p[3] for p in points]
    rows, vrows = _base_states(ds, ms, gs, dt=dt)
    nsteps = int(round(T / dt))
    rec_steps = [s for s in range(nsteps)
                 if abs(((s + 1) * dt) / rec_every
                        - round(((s + 1) * dt) / rec_every))
                 < dt / rec_every / 2]
    times = rec_every * (np.arange(len(rec_steps)) + 1)
    amps = np.zeros((P, len(rec_steps)))
    vorts = np.zeros((P, len(rec_steps)))
    x = np.arange(LX)
    for lo in range(0, P, chunk):
        hi = min(P, lo + chunk)
        th = np.repeat(rows[lo:hi, :, None], LX, axis=2).copy()
        v = np.repeat(vrows[lo:hi, :, None], LX, axis=2).copy()
        for j in range(lo, hi):
            if amp > 0:
                th[j - lo] += shear2.interface_perturbation(modes[j], amp)
        om = _omega_rows(ds[lo:hi])[:, :, None]
        inv_m = (1.0 / ms[lo:hi])[:, None, None]
        gam = gs[lo:hi][:, None, None]
        kernels = np.exp(-2j * np.pi
                         * np.array(modes[lo:hi])[:, None] * x[None, :]
                         / LX)
        rec_set = set(rec_steps)
        fi = 0
        for s in range(nsteps):
            def deriv(th_, v_):
                return v_, (_force_grid(th_, om) - gam * v_) * inv_m
            k1t, k1v = deriv(th, v)
            k2t, k2v = deriv(th + 0.5 * dt * k1t, v + 0.5 * dt * k1v)
            k3t, k3v = deriv(th + 0.5 * dt * k2t, v + 0.5 * dt * k2v)
            k4t, k4v = deriv(th + dt * k3t, v + dt * k3v)
            th = th + dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
            v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
            if s in rec_set:
                jump = wrap(th[:, LY // 2] - th[:, LY // 2 - 1])
                jump = jump - jump.mean(axis=1, keepdims=True)
                coeff = np.mean(jump * kernels, axis=1)
                amps[lo:hi, fi] = 2 * np.abs(coeff)
                vorts[lo:hi, fi] = vort_counts(th)
                fi += 1
    out = []
    for j in range(P):
        env = np.array([amps[j, max(0, i - 19):i + 1].max()
                        for i in range(len(times))])
        cross = np.argmax(env >= 0.2) if (env >= 0.2).any() else None
        rate, n = shear2.fit_growth_rate(times, amps[j])
        out.append({
            "ampmax": float(amps[j].max()),
            "t_cross": None if cross is None else float(times[cross]),
            "vortmax": float(vorts[j].max()),
            "growth_rate": None if np.isnan(rate) else rate,
            "growth_n": n,
        })
    return out


def parabolic_peak(xs, ys):
    """Argmax with parabolic refinement from neighbours.
    Returns (x_peak, y_peak, i_argmax). Edge argmax: no
    refinement."""
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    i = int(np.argmax(ys))
    if i == 0 or i == len(xs) - 1:
        return float(xs[i]), float(ys[i]), i
    x0, x1, x2 = xs[i - 1], xs[i], xs[i + 1]
    y0, y1, y2 = ys[i - 1], ys[i], ys[i + 1]
    den = (x0 - x1) * (x0 - x2) * (x1 - x2)
    if den == 0:
        return float(x1), float(y1), i
    a = (x2 * (y1 - y0) + x1 * (y0 - y2) + x0 * (y2 - y1)) / den
    b = (x2 ** 2 * (y0 - y1) + x1 ** 2 * (y2 - y0)
         + x0 ** 2 * (y1 - y2)) / den
    if a >= 0:
        return float(x1), float(y1), i
    xp = -b / (2 * a)
    if not (x0 <= xp <= x2):
        return float(x1), float(y1), i
    c = y1 - a * x1 ** 2 - b * x1
    return float(xp), float(a * xp ** 2 + b * xp + c), i


def crossing(xs, ys, level, direction):
    """First x where ys crosses level in `direction` (+1 up,
    -1 down), linear interpolation; None if never."""
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    for i in range(len(xs) - 1):
        if direction > 0 and ys[i] < level <= ys[i + 1]:
            f = (level - ys[i]) / (ys[i + 1] - ys[i])
            return float(xs[i] + f * (xs[i + 1] - xs[i]))
        if direction < 0 and ys[i] >= level > ys[i + 1]:
            f = (ys[i] - level) / (ys[i] - ys[i + 1])
            return float(xs[i] + f * (xs[i + 1] - xs[i]))
    return None
