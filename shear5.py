# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Shear-vortex membrane v0.5.0 — band-existence map.

Generalized growth scan: same dynamics/protocol as
shear4.growth_scan_fast (x-uniform base state + deterministic
interface perturbation amp=0.01, T=80, dt=0.05, eta=0, RK4),
with strip height LY as a parameter (shear.py fixes LY=24;
here ly in {16,24,32} tests strip-width / stream-width
dependence) and without the vortex-count readout (existence
is scored on ampmax only; skipping vort_counts is a pure
speed change, ampmax equivalence at ly=24 tested against
shear4). Base-state prep identical to shear3._base_states
but ly-general. Interface perturbation identical formula to
shear2.interface_perturbation with ly-general interface row.

Classical toy only. "Solar wind", "filament", "heliosphere",
"Kelvin-Helmholtz" are analogies for frequency shear and
phase winding at an interface. No claims about real
heliophysics or plasma.
"""

import numpy as np

from shear import LX, K_BASE, wrap


def omega_rows(delta, ly):
    delta = np.atleast_1d(np.asarray(delta, float))
    sign = np.where(np.arange(ly) < ly // 2, -0.5, 0.5)
    return delta[:, None] * sign[None, :]


def base_states(deltas, ms, gammas, ly, T_prep=200.0, dt=0.05):
    om = omega_rows(deltas, ly)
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


def interface_perturbation_ly(mode, amp, ly):
    x = np.arange(LX)
    cosx = np.cos(2 * np.pi * mode * x / LX)
    pert = np.zeros((ly, LX))
    for y in range(ly):
        if y >= ly // 2:
            s, d = 0.5, y - ly // 2
        else:
            s, d = -0.5, ly // 2 - 1 - y
        pert[y] = amp * s * np.exp(-d / 2.0) * cosx
    return pert


def _force_lean(th, om):
    A = np.empty_like(th)
    A[:, :, :-1] = np.sin(th[:, :, 1:] - th[:, :, :-1])
    A[:, :, -1] = np.sin(th[:, :, 0] - th[:, :, -1])
    out = A - np.roll(A, 1, axis=2)
    B = np.sin(th[:, 1:] - th[:, :-1])
    out[:, 0] += B[:, 0]
    out[:, 1:-1] += B[:, 1:] - B[:, :-1]
    out[:, -1] += -B[:, -1]
    out *= K_BASE
    out += om
    return out


def growth_scan_ly(points, ly=24, amp=0.01, T=80.0, dt=0.05,
                   rec_every=0.25, chunk=128):
    """points: list of (m, delta, gamma, mode), all at strip
    height ly. Returns list of dicts ampmax / t_cross (same
    definitions as shear4; no vortmax/growth_rate)."""
    P = len(points)
    ms = np.array([p[0] for p in points], float)
    ds = np.array([p[1] for p in points], float)
    gs = np.array([p[2] for p in points], float)
    modes = [p[3] for p in points]
    rows, vrows = base_states(ds, ms, gs, ly, dt=0.05)
    nsteps = int(round(T / dt))
    rec_steps = [s for s in range(nsteps)
                 if abs(((s + 1) * dt) / rec_every
                        - round(((s + 1) * dt) / rec_every))
                 < dt / rec_every / 2]
    times = rec_every * (np.arange(len(rec_steps)) + 1)
    amps = np.zeros((P, len(rec_steps)))
    x = np.arange(LX)
    rec_set = set(rec_steps)
    for lo in range(0, P, chunk):
        hi = min(P, lo + chunk)
        th = np.repeat(rows[lo:hi, :, None], LX, axis=2).copy()
        v = np.repeat(vrows[lo:hi, :, None], LX, axis=2).copy()
        for j in range(lo, hi):
            if amp > 0:
                th[j - lo] += interface_perturbation_ly(
                    modes[j], amp, ly)
        om = omega_rows(ds[lo:hi], ly)[:, :, None]
        inv_m = (1.0 / ms[lo:hi])[:, None, None]
        gam = gs[lo:hi][:, None, None]
        kernels = np.exp(-2j * np.pi
                         * np.array(modes[lo:hi])[:, None] * x[None, :]
                         / LX)
        fi = 0
        for s in range(nsteps):
            k1t = v
            k1v = (_force_lean(th, om) - gam * v) * inv_m
            th2 = th + 0.5 * dt * k1t
            v2 = v + 0.5 * dt * k1v
            k2t = v2
            k2v = (_force_lean(th2, om) - gam * v2) * inv_m
            th3 = th + 0.5 * dt * k2t
            v3 = v + 0.5 * dt * k2v
            k3t = v3
            k3v = (_force_lean(th3, om) - gam * v3) * inv_m
            th4 = th + dt * k3t
            v4 = v + dt * k3v
            k4t = v4
            k4v = (_force_lean(th4, om) - gam * v4) * inv_m
            th = th + dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
            v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
            if s in rec_set:
                jump = wrap(th[:, ly // 2] - th[:, ly // 2 - 1])
                jump = jump - jump.mean(axis=1, keepdims=True)
                coeff = np.mean(jump * kernels, axis=1)
                amps[lo:hi, fi] = 2 * np.abs(coeff)
                fi += 1
    out = []
    for j in range(P):
        env = np.array([amps[j, max(0, i - 19):i + 1].max()
                        for i in range(len(times))])
        cross = np.argmax(env >= 0.2) if (env >= 0.2).any() else None
        out.append({
            "ampmax": float(amps[j].max()),
            "t_cross": None if cross is None else float(times[cross]),
        })
    return out


# Frozen v0.4.0 pooled mode-4 band centres in u = Delta*sqrt(m)
# (results_v0.4.0.md).
U_CENTRES = [1.112, 1.501, 2.416, 2.907, 3.544, 4.472,
             5.850, 6.708, 8.050, 8.431]


def existence(us, ampmax, centres=U_CENTRES, half_window=0.35,
              level=1.0):
    """For each predicted centre, existence = any grid point
    with |u-centre| <= half_window reaching ampmax >= level.
    Returns list of (exists_bool, max_ampmax_in_window)."""
    us = np.asarray(us, float)
    a = np.asarray(ampmax, float)
    out = []
    for c in centres:
        m = np.abs(us - c) <= half_window + 1e-9
        mx = float(a[m].max()) if m.any() else 0.0
        out.append((bool(mx >= level), mx))
    return out
