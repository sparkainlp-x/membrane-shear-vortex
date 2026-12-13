# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Shear-vortex membrane v0.2.0 — inertial (swing-equation) variant.

Second-order Kuramoto on the v0.1.0 strip:

  m * theta'' + gamma * theta' = omega(y) + K * sum sin(theta_j-theta_i)
                                 + eta * noise

Question: does inertia give the toy a true Kelvin-Helmholtz-style
instability — vortex nucleation at eta=0 above a shear threshold,
seeded by perturbation growth rather than noise? See
prereg_v0.2.0.md (frozen before measuring).

Integrator: classical RK4 on (theta, v) for the deterministic part;
noise added as an Euler-Maruyama kick to v each step,
v += (eta/m) * sqrt(dt) * N(0,1), so the m->0, gamma=1 limit
matches v0.1.0's SDE d(theta) = (...)dt + eta dW. m=0 is handled
by the exact v0.1.0 first-order code path (shear.run).

Classical toy only. "Solar wind", "filament", "heliosphere",
"Kelvin-Helmholtz" are analogies for frequency shear and phase
winding at an interface. No claims about real heliophysics or
plasma.
"""

import numpy as np

import shear
from shear import LX, LY, K_BASE, SIG0, wrap, frame_metrics, track  # noqa: F401

DT2 = 0.05  # scored dt (RK4); dt-halving arm validates
GAMMA_BASE = 1.0
TRIALS = 8


def omega_field(delta):
    rows = np.arange(LY)[:, None]
    return np.where(rows < LY // 2, -delta / 2, delta / 2) * np.ones((LY, LX))


def force(th, om, K=K_BASE):
    dx = np.sin(np.roll(th, 1, 1) - th) + np.sin(np.roll(th, -1, 1) - th)
    up = np.zeros_like(th)
    dn = np.zeros_like(th)
    up[1:] = np.sin(th[:-1] - th[1:])
    dn[:-1] = np.sin(th[1:] - th[:-1])
    return om + K * (dx + up + dn)


def run_inertial(rng, delta, m=1.0, gamma=GAMMA_BASE, K=K_BASE, eta=0.0,
                 T=120.0, dt=DT2, record_from=40.0, rec_every=0.5,
                 th0=None, v0=None, pert=None, sig0=SIG0):
    """One inertial trial. Returns frames array (n_frames, LY, LX).

    m must be > 0; for the overdamped limit use shear.run.
    Initial phases: Gaussian jitter sig0 about 0 (as v0.1.0)
    unless th0 given; initial velocity 0 unless v0 given.
    pert: optional array added to initial phases (deterministic
    perturbation protocol).
    """
    if m <= 0:
        raise ValueError("m must be > 0; use shear.run for m=0")
    om = omega_field(delta)
    th = rng.normal(0, sig0, (LY, LX)) if th0 is None else np.array(th0, float)
    if pert is not None:
        th = th + pert
    v = np.zeros_like(th) if v0 is None else np.array(v0, float)
    frames = []
    nsteps = int(round(T / dt))
    for s in range(nsteps):
        t = (s + 1) * dt

        def deriv(th_, v_):
            return v_, (force(th_, om, K) - gamma * v_) / m

        k1t, k1v = deriv(th, v)
        k2t, k2v = deriv(th + 0.5 * dt * k1t, v + 0.5 * dt * k1v)
        k3t, k3v = deriv(th + 0.5 * dt * k2t, v + 0.5 * dt * k2v)
        k4t, k4v = deriv(th + dt * k3t, v + dt * k3v)
        th = th + dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
        v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        if eta > 0:
            v = v + (eta / m) * np.sqrt(dt) * rng.normal(0, 1, th.shape)
        if t >= record_from and abs(t / rec_every - round(t / rec_every)) < dt / rec_every / 2:
            frames.append(th.copy())
    return np.array(frames)


def twisted_state(delta, K=K_BASE):
    """x-uniform phase-locked state (rows only), Omega=0 by symmetry.

    Solves 0 = omega_y + K*(sin(th_{y-1}-th_y) + sin(th_{y+1}-th_y))
    (open y, x-neighbours cancel) by Newton iteration from a linear
    ramp. Returns (LY,) row phases, or None if Newton fails to
    converge (no locked state at this shear).
    """
    om = np.where(np.arange(LY) < LY // 2, -delta / 2, delta / 2)
    th = np.linspace(-1.0, 1.0, LY)
    for _ in range(200):
        f = om.copy()
        f[1:] += K * np.sin(th[:-1] - th[1:])
        f[:-1] += K * np.sin(th[1:] - th[:-1])
        if np.max(np.abs(f)) < 1e-12:
            return th
        J = np.zeros((LY, LY))
        for y in range(LY):
            if y > 0:
                J[y, y - 1] += K * np.cos(th[y - 1] - th[y])
                J[y, y] -= K * np.cos(th[y - 1] - th[y])
            if y < LY - 1:
                J[y, y + 1] += K * np.cos(th[y + 1] - th[y])
                J[y, y] -= K * np.cos(th[y + 1] - th[y])
        # J is singular (global phase invariance); pin row 0. Sum of
        # all equations is sum(omega)=0, so satisfying LY-1 of them
        # satisfies the last too if a locked state exists.
        J[0, :] = 0.0
        J[0, 0] = 1.0
        f[0] = 0.0
        try:
            step = np.linalg.solve(J, f)
        except np.linalg.LinAlgError:
            return None
        th = th - step
        if np.max(np.abs(step)) > 10:
            return None
    return None


def interface_perturbation(mode, amp):
    """Deterministic interface perturbation: antisymmetric cosine
    modulation of the two interface rows, decaying envelope in y.

    pert[y, x] = amp * cos(2*pi*mode*x/LX) * s(y) * exp(-|y-y_int|/2)
    with s = +1/2 above interface, -1/2 below, so the interface
    jump is modulated with amplitude ~amp at the interface rows.
    """
    x = np.arange(LX)
    cosx = np.cos(2 * np.pi * mode * x / LX)
    pert = np.zeros((LY, LX))
    for y in range(LY):
        if y >= LY // 2:
            s, d = 0.5, y - LY // 2
        else:
            s, d = -0.5, LY // 2 - 1 - y
        pert[y] = amp * s * np.exp(-d / 2.0) * cosx
    return pert


def jump_mode_amplitude(th, mode):
    """Amplitude of Fourier mode `mode` in the interface jump."""
    jump = wrap(th[LY // 2] - th[LY // 2 - 1])
    jump = jump - np.mean(jump)
    coeff = np.mean(jump * np.exp(-2j * np.pi * mode * np.arange(LX) / LX))
    return float(2 * np.abs(coeff))


def uniform_base_state(delta, m, gamma=GAMMA_BASE, K=K_BASE, T_prep=200.0,
                       dt=DT2):
    """x-uniform base state at given shear: integrate the 1D row
    dynamics (x-neighbours cancel) with the same m, gamma from
    rest, long enough to reach the locked state (Delta <= K/6)
    or the uniformly slipping state (Delta > K/6). Returns
    (theta_rows, v_rows) snapshot. Deterministic.
    """
    om = np.where(np.arange(LY) < LY // 2, -delta / 2, delta / 2)
    th = np.zeros(LY)
    v = np.zeros(LY)

    def deriv(th_, v_):
        f = om.copy()
        f[1:] += K * np.sin(th_[:-1] - th_[1:])
        f[:-1] += K * np.sin(th_[1:] - th_[:-1])
        return v_, (f - gamma * v_) / m

    for _ in range(int(round(T_prep / dt))):
        k1t, k1v = deriv(th, v)
        k2t, k2v = deriv(th + 0.5 * dt * k1t, v + 0.5 * dt * k1v)
        k3t, k3v = deriv(th + 0.5 * dt * k2t, v + 0.5 * dt * k2v)
        k4t, k4v = deriv(th + dt * k3t, v + dt * k3v)
        th = th + dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
        v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
    return th, v


def growth_run(delta, m, gamma=GAMMA_BASE, K=K_BASE, mode=4, amp=0.01,
               T=60.0, dt=DT2, rec_every=0.25):
    """Perturbation growth protocol at eta=0.

    Start at the x-uniform base state (locked or uniformly
    slipping; see uniform_base_state) plus the deterministic
    interface perturbation (amp, mode). Record the jump-mode
    amplitude and vortex count vs time. Deterministic (no RNG):
    identical inputs give identical outputs; the
    zero-perturbation control is amp=0.
    """
    rows, vrows = uniform_base_state(delta, m, gamma, K)
    th0 = np.repeat(rows[:, None], LX, axis=1)
    v0 = np.repeat(vrows[:, None], LX, axis=1)
    pert = interface_perturbation(mode, amp) if amp > 0 else None
    rng = np.random.default_rng(0)  # unused at eta=0, sig0=0
    frames = run_inertial(rng, delta, m=m, gamma=gamma, K=K, eta=0.0,
                          T=T, dt=dt, record_from=0.0, rec_every=rec_every,
                          th0=th0, v0=v0, pert=pert, sig0=0.0)
    times = rec_every * (np.arange(len(frames)) + 1)
    amps = np.array([jump_mode_amplitude(f, mode) for f in frames])
    vorts = np.array([frame_metrics(f)["vort"] for f in frames])
    return {"times": times, "amps": amps, "vorts": vorts,
            "jump0": float(wrap(rows[LY // 2] - rows[LY // 2 - 1]))}


def summarize(frames):
    """Same summary as shear.summarize (kept local to avoid
    ambiguity about which module's readout is used)."""
    return shear.summarize(frames)


def fit_growth_rate(times, amps, amp_lo=0.03, amp_hi=0.5, env_window=20):
    """Envelope growth rate: rolling-max envelope of the mode
    amplitude (window env_window frames; the raw amplitude
    oscillates with the slipping period), log-linear fit where
    amp_lo <= envelope <= amp_hi (pre-saturation). Returns
    (rate, n_points); rate is nan if fewer than 4 points."""
    env = np.array([amps[max(0, i - env_window + 1):i + 1].max()
                    for i in range(len(amps))])
    mask = (env >= amp_lo) & (env <= amp_hi)
    if np.sum(mask) < 4:
        return float("nan"), int(np.sum(mask))
    slope = np.polyfit(times[mask], np.log(env[mask]), 1)[0]
    return float(slope), int(np.sum(mask))


def _force_batch(th, om, K):
    """th: (B, LY, LX); om: (LY, LX)."""
    dx = np.sin(np.roll(th, 1, 2) - th) + np.sin(np.roll(th, -1, 2) - th)
    up = np.zeros_like(th)
    dn = np.zeros_like(th)
    up[:, 1:] = np.sin(th[:, :-1] - th[:, 1:])
    dn[:, :-1] = np.sin(th[:, 1:] - th[:, :-1])
    return om + K * (dx + up + dn)


def run_batch(rng, delta, batch=TRIALS, m=1.0, gamma=GAMMA_BASE, K=K_BASE,
              eta=0.0, T=120.0, dt=0.05, record_from=40.0, rec_every=0.5,
              sig0=SIG0):
    """Batched inertial trials (independent jitter/noise per trial).
    Returns frames (batch, n_frames, LY, LX). Same dynamics and
    integrator as run_inertial; batching only vectorizes trials.
    """
    if m <= 0:
        raise ValueError("m must be > 0; use shear.run for m=0")
    om = omega_field(delta)
    th = rng.normal(0, sig0, (batch, LY, LX))
    v = np.zeros_like(th)
    frames = []
    for s in range(int(round(T / dt))):
        t = (s + 1) * dt

        def deriv(th_, v_):
            return v_, (_force_batch(th_, om, K) - gamma * v_) / m

        k1t, k1v = deriv(th, v)
        k2t, k2v = deriv(th + 0.5 * dt * k1t, v + 0.5 * dt * k1v)
        k3t, k3v = deriv(th + 0.5 * dt * k2t, v + 0.5 * dt * k2v)
        k4t, k4v = deriv(th + dt * k3t, v + dt * k3v)
        th = th + dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
        v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        if eta > 0:
            v = v + (eta / m) * np.sqrt(dt) * rng.normal(0, 1, th.shape)
        if t >= record_from and abs(t / rec_every - round(t / rec_every)) < dt / rec_every / 2:
            frames.append(th.copy())
    return np.array(frames).transpose(1, 0, 2, 3)
