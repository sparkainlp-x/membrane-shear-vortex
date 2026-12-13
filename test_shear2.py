# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for shear2.py — inertial integrator, base state, growth
protocol, controls. Short runs only; scored values live in
results_v0.2.0.json."""

import numpy as np

import shear
import shear2
from shear import LY, wrap


def test_twisted_state_depinning():
    # Locked state exists iff Delta <= K/6; sin(jump) = 6*Delta/K.
    r = shear2.twisted_state(0.1)
    assert r is not None
    jump = wrap(r[LY // 2] - r[LY // 2 - 1])
    assert abs(np.sin(jump) - 0.6) < 1e-6
    assert shear2.twisted_state(0.5) is None


def test_zero_perturbation_stays_uniform():
    g = shear2.growth_run(0.5, 10.0, mode=4, amp=0.0, T=20.0, dt=0.05)
    assert g["amps"].max() <= 1e-9
    assert g["vorts"].max() == 0


def test_perturbation_grows_at_unstable_point():
    g = shear2.growth_run(0.5, 5.0, mode=4, amp=0.01, T=80.0, dt=0.05)
    assert g["amps"].max() >= 1.0
    assert g["vorts"].max() > 0


def test_perturbation_decays_at_stable_point():
    g = shear2.growth_run(2.0, 5.0, mode=4, amp=0.01, T=40.0, dt=0.05)
    assert g["amps"].max() <= 0.05
    assert g["vorts"].max() == 0


def test_small_m_no_nucleation_eta0():
    rng = np.random.default_rng(11)
    fr = shear2.run_batch(rng, 0.5, batch=4, m=0.2, eta=0.0,
                          T=80.0, dt=0.05, record_from=40.0)
    vals = [shear.summarize(fr[i])["vort"] for i in range(4)]
    assert np.mean(vals) <= 0.5


def test_batch_deterministic_same_seed():
    f1 = shear2.run_batch(np.random.default_rng(3), 0.5, batch=2, m=5.0,
                          T=20.0, dt=0.05, record_from=10.0)
    f2 = shear2.run_batch(np.random.default_rng(3), 0.5, batch=2, m=5.0,
                          T=20.0, dt=0.05, record_from=10.0)
    assert np.array_equal(f1, f2)


def test_dt_halving_growth_consistent():
    g1 = shear2.growth_run(0.5, 5.0, mode=4, amp=0.01, T=80.0, dt=0.05)
    g2 = shear2.growth_run(0.5, 5.0, mode=4, amp=0.01, T=80.0, dt=0.025)
    assert g1["amps"].max() >= 1.0 and g2["amps"].max() >= 1.0


def test_m_must_be_positive():
    try:
        shear2.run_inertial(np.random.default_rng(0), 0.5, m=0.0, T=1.0)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
