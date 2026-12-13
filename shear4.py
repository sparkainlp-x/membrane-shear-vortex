# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Shear-vortex membrane v0.4.0 — fine (Delta, mode) band map.

Lean batched growth scan: same dynamics/protocol as
shear3.growth_scan (x-uniform base state + deterministic
interface perturbation, eta=0, RK4), with a lean force
evaluation (2 sin arrays instead of 4; matches shear3 force
to ~1e-15, ampmax equivalence tested). Scored dt=0.05:
pilot found dt=0.1 creates spurious growth bands (m=5,
mode 4, Delta=0.80/1.05/1.75 spike at dt=0.1, stable at
dt=0.05 and dt=0.025, which agree) — RK4 phase error
shifts the narrow resonance condition. dt guard claim in
prereg_v0.4.0.md re-tests dt=0.025 vs 0.05 membership.

Also: slip_rate (mean interface-jump rotation rate of the
x-uniform base state) for the harmonic-matching analysis.

Classical toy only. "Solar wind", "filament", "heliosphere",
"Kelvin-Helmholtz" are analogies for frequency shear and phase
winding at an interface. No claims about real heliophysics or
plasma.
"""

import numpy as np

import shear
import shear2
import shear3
from shear import LX, LY, K_BASE, wrap


def _force_lean(th, om, out=None):
    """Force, lean form. th (B, LY, LX), om (B, LY, 1).

    Uses sin(th_{x-1}-th_x) = -A[x-1] with A[x]=sin(th_{x+1}-th_x)
    (and the y analogue): 2 sin arrays instead of 4. Matches
    shear3._force_grid to ~1e-15 (addition order only; tested).
    """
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


def growth_scan_fast(points, amp=0.01, T=80.0, dt=0.1,
                     rec_every=0.25, chunk=256):
    """Batched deterministic perturbation growth.

    points: list of (m, delta, gamma, mode). Returns list of
    dicts ampmax / t_cross / vortmax / growth_rate, same
    definitions as shear3.growth_scan.
    """
    P = len(points)
    ms = np.array([p[0] for p in points], float)
    ds = np.array([p[1] for p in points], float)
    gs = np.array([p[2] for p in points], float)
    modes = [p[3] for p in points]
    rows, vrows = shear3._base_states(ds, ms, gs, dt=0.05)
    nsteps = int(round(T / dt))
    rec_steps = [s for s in range(nsteps)
                 if abs(((s + 1) * dt) / rec_every
                        - round(((s + 1) * dt) / rec_every))
                 < dt / rec_every / 2]
    times = rec_every * (np.arange(len(rec_steps)) + 1)
    amps = np.zeros((P, len(rec_steps)))
    vorts = np.zeros((P, len(rec_steps)))
    x = np.arange(LX)
    rec_set = set(rec_steps)
    for lo in range(0, P, chunk):
        hi = min(P, lo + chunk)
        B = hi - lo
        th = np.repeat(rows[lo:hi, :, None], LX, axis=2).copy()
        v = np.repeat(vrows[lo:hi, :, None], LX, axis=2).copy()
        for j in range(lo, hi):
            if amp > 0:
                th[j - lo] += shear2.interface_perturbation(modes[j], amp)
        om = shear3._omega_rows(ds[lo:hi])[:, :, None]
        inv_m = (1.0 / ms[lo:hi])[:, None, None]
        gam = gs[lo:hi][:, None, None]
        kernels = np.exp(-2j * np.pi
                         * np.array(modes[lo:hi])[:, None] * x[None, :]
                         / LX)
        buf = [np.empty_like(th) for _ in range(4)]
        fi = 0
        for s in range(nsteps):
            # RK4 with stage derivatives (kt, kv) in buf pairs:
            # k1: f(th); k2: f(th+.5dt k1t); etc. kv = (F-gam v)/m
            k1t = v
            k1v = (_force_lean(th, om, buf[0]) - gam * v) * inv_m
            th2 = th + 0.5 * dt * k1t
            v2 = v + 0.5 * dt * k1v
            k2t = v2
            k2v = (_force_lean(th2, om, buf[1]) - gam * v2) * inv_m
            th3 = th + 0.5 * dt * k2t
            v3 = v + 0.5 * dt * k2v
            k3t = v3
            k3v = (_force_lean(th3, om, buf[2]) - gam * v3) * inv_m
            th4 = th + dt * k3t
            v4 = v + dt * k3v
            k4t = v4
            k4v = (_force_lean(th4, om, buf[3]) - gam * v4) * inv_m
            th = th + dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
            v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
            if s in rec_set:
                jump = wrap(th[:, LY // 2] - th[:, LY // 2 - 1])
                jump = jump - jump.mean(axis=1, keepdims=True)
                coeff = np.mean(jump * kernels, axis=1)
                amps[lo:hi, fi] = 2 * np.abs(coeff)
                vorts[lo:hi, fi] = shear3.vort_counts(th)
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


def slip_rate(delta, m, gamma=1.0, T=200.0, dt=0.05):
    """Mean unwrapped interface-jump rotation rate (rad/time)
    of the x-uniform base state after prep. ~0 in the locked
    regime (Delta <= K/6), rising toward Delta when slipping.
    Deterministic."""
    rows, vrows = shear2.uniform_base_state(delta, m, gamma)
    th, v = rows.copy(), vrows.copy()
    om = np.where(np.arange(LY) < LY // 2, -delta / 2, delta / 2)

    def deriv(th_, v_):
        f = om.copy()
        f[1:] += K_BASE * np.sin(th_[:-1] - th_[1:])
        f[:-1] += K_BASE * np.sin(th_[1:] - th_[:-1])
        return v_, (f - gamma * v_) / m

    prev = wrap(th[LY // 2] - th[LY // 2 - 1])
    total = 0.0
    for _ in range(int(round(T / dt))):
        k1t, k1v = deriv(th, v)
        k2t, k2v = deriv(th + 0.5 * dt * k1t, v + 0.5 * dt * k1v)
        k3t, k3v = deriv(th + 0.5 * dt * k2t, v + 0.5 * dt * k2v)
        k4t, k4v = deriv(th + dt * k3t, v + dt * k3v)
        th = th + dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
        v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        cur = wrap(th[LY // 2] - th[LY // 2 - 1])
        total += wrap(cur - prev)
        prev = cur
    return float(total / T)


def spike_bands(ds, ampmax, level=1.0):
    """Contiguous Delta bands where ampmax >= level.
    Returns list of (d_lo, d_hi, d_centre) with edges linearly
    interpolated on ampmax crossing `level` (grid edges kept
    as-is when the band touches them)."""
    ds = np.asarray(ds, float)
    a = np.asarray(ampmax, float)
    bands = []
    i = 0
    n = len(ds)
    while i < n:
        if a[i] >= level:
            j = i
            while j + 1 < n and a[j + 1] >= level:
                j += 1
            if i == 0:
                lo = ds[0]
            else:
                f = (level - a[i - 1]) / (a[i] - a[i - 1])
                lo = ds[i - 1] + f * (ds[i] - ds[i - 1])
            if j == n - 1:
                hi = ds[-1]
            else:
                f = (level - a[j]) / (a[j + 1] - a[j])
                hi = ds[j] + f * (ds[j + 1] - ds[j])
            bands.append((float(lo), float(hi), float(0.5 * (lo + hi))))
            i = j + 1
        else:
            i += 1
    return bands
