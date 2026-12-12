# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Shear-vortex membrane v0.1.0 — IMAP filament analogue.

Two Kuramoto streams (fast/slow natural frequency) meet at an
interface on a 96x24 strip, periodic along the interface.
Shear = frequency difference Delta. Vortex = plaquette phase
winding. See prereg_v0.1.0.md (frozen before measuring).

Classical toy only. "Solar wind", "filament", "vortex",
"heliosphere" are analogies for frequency shear and phase
winding at an interface. No claims about real heliophysics,
plasma, or NASA data.
"""

import numpy as np

LX, LY, DT = 96, 24, 0.05
K_BASE, ETA_BASE = 1.0, 0.6
SIG0 = 0.1
TRIALS = 8


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def vortices(th):
    """Plaquette winding (LY-1, LX), periodic in x. Values -1/0/+1."""
    a, b = th[:-1], np.roll(th[:-1], -1, axis=1)
    c, d = np.roll(th[1:], -1, axis=1), th[1:]
    w = (wrap(b - a) + wrap(c - b) + wrap(d - c) + wrap(a - d)) / (2 * np.pi)
    return np.round(w).astype(int)


def interface_jump(th):
    return wrap(th[LY // 2] - th[LY // 2 - 1])


def frame_metrics(th):
    v = vortices(th)
    jump = interface_jump(th)
    band = v[LY // 2 - 3:LY // 2 + 2]
    return {
        "vort": float(np.sum(np.abs(v))),
        "vort_band": float(np.sum(np.abs(band))),
        "rough": float(np.std(jump)),
        "r_int": float(np.abs(np.mean(np.exp(1j * jump)))),
    }


def run(rng, delta, K=K_BASE, eta=ETA_BASE, T=120.0, record_from=40.0,
        rec_every=0.5, k_int=None, ramp=None):
    """One trial. Returns (frames, deltas_at_frames)."""
    th = rng.normal(0, SIG0, (LY, LX))
    frames, deltas = [], []
    rows = np.arange(LY)[:, None]
    for s in range(int(round(T / DT))):
        t = (s + 1) * DT
        D = ramp(t) if ramp is not None else delta
        om = np.where(rows < LY // 2, -D / 2, D / 2) * np.ones((LY, LX))
        dx = np.sin(np.roll(th, 1, 1) - th) + np.sin(np.roll(th, -1, 1) - th)
        up = np.zeros_like(th)
        dn = np.zeros_like(th)
        up[1:] = np.sin(th[:-1] - th[1:])
        dn[:-1] = np.sin(th[1:] - th[:-1])
        if k_int is not None and K != 0:
            dn[LY // 2 - 1] *= k_int / K
            up[LY // 2] *= k_int / K
        th = th + DT * (om + K * (dx + up + dn))
        if eta > 0:
            th = th + eta * np.sqrt(DT) * rng.normal(0, 1, th.shape)
        if t >= record_from and abs(t / rec_every - round(t / rec_every)) < DT / rec_every / 2:
            frames.append(th.copy())
            deltas.append(D)
    return np.array(frames), np.array(deltas)


def summarize(frames):
    ms = [frame_metrics(th) for th in frames]
    out = {k: float(np.mean([m[k] for m in ms])) for k in ms[0]}
    # Fraction of vortices in the interface band: ratio of totals
    # over frames (prereg C14), not mean of per-frame ratios.
    tot = sum(m["vort"] for m in ms)
    out["vort_band_frac"] = float(sum(m["vort_band"] for m in ms) / tot) if tot else 0.0
    return out


def track(frames, dt_rec=0.25):
    """Greedy same-sign nearest-neighbour vortex tracking.

    Returns dict with mean vx by sign and completed lifetimes.
    """
    moves = {1: [], -1: []}
    lifetimes = []
    active = {}  # id -> (x, y, sign, age_frames)
    nid = 0
    for th in frames:
        v = vortices(th)
        ys, xs = np.nonzero(v)
        used, new = set(), {}
        for y, x in zip(ys, xs):
            s = int(v[y, x])
            best, bd = None, 1e9
            for i, (ax, ay, asg, age) in active.items():
                if asg != s or i in used:
                    continue
                d = min(abs(x - ax), LX - abs(x - ax)) + abs(y - ay)
                if d < bd:
                    bd, best = d, i
            if best is not None and bd <= 4:
                ax, ay, asg, age = active[best]
                used.add(best)
                dx = x - ax
                if dx > LX // 2:
                    dx -= LX
                if dx < -LX // 2:
                    dx += LX
                moves[s].append(dx / dt_rec)
                new[best] = (x, y, s, age + 1)
            else:
                new[nid] = (x, y, s, 1)
                nid += 1
        for i, (ax, ay, asg, age) in active.items():
            if i not in used:
                lifetimes.append(age * dt_rec)
        active = new
    return {
        "vx_pos": float(np.mean(moves[1])) if moves[1] else 0.0,
        "vx_neg": float(np.mean(moves[-1])) if moves[-1] else 0.0,
        "n_moves_pos": len(moves[1]),
        "n_moves_neg": len(moves[-1]),
        "lifetime_mean": float(np.mean(lifetimes)) if lifetimes else 0.0,
        "lifetime_median": float(np.median(lifetimes)) if lifetimes else 0.0,
        "n_tracks": len(lifetimes),
    }
