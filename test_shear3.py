# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for shear3.py — grid runner equivalence, growth scan
equivalence, boundary/peak helpers. Short runs only; scored
values live in results_v0.3.0.json."""

import numpy as np

import shear
import shear2
import shear3


def test_run_grid_matches_run_inertial_same_jitter():
    rng = np.random.default_rng(7)
    th0 = rng.normal(0, shear.SIG0, (4, shear.LY, shear.LX))
    vals = []
    for i in range(4):
        f = shear2.run_inertial(np.random.default_rng(0), 0.75,
                                m=5.0, eta=0.0, T=60.0,
                                record_from=20.0, th0=th0[i])
        vals.append(shear.summarize(f)["vort"])
    g = shear3.run_grid(np.random.default_rng(0), [(5.0, 0.75, 1.0)],
                        trials=4, T=60.0, record_from=20.0, th0=th0)
    assert np.max(np.abs(np.array(vals) - g["per_trial"][0])) < 1e-12


def test_run_grid_deterministic_same_seed():
    pts = [(5.0, 0.75, 1.0), (10.0, 0.5, 1.0)]
    g1 = shear3.run_grid(np.random.default_rng(3), pts, trials=2,
                         T=40.0, record_from=20.0)
    g2 = shear3.run_grid(np.random.default_rng(3), pts, trials=2,
                         T=40.0, record_from=20.0)
    assert np.array_equal(g1["per_trial"], g2["per_trial"])


def test_run_grid_mixed_parameters():
    # Different (m, Delta, gamma) in one batch; stable point
    # stays near zero, island point nucleates.
    pts = [(0.2, 0.5, 1.0), (5.0, 0.75, 1.0), (5.0, 0.75, 2.0)]
    g = shear3.run_grid(np.random.default_rng(5), pts, trials=4)
    assert g["vort_mean"][0] <= 0.5
    assert g["vort_mean"][1] >= 1.0
    assert g["vort_mean"][2] <= 0.5


def test_growth_scan_matches_growth_run():
    pts = [(5.0, 0.5, 1.0, 4), (5.0, 2.0, 1.0, 4)]
    gs = shear3.growth_scan(pts, amp=0.01, T=80.0)
    for (m, D, gam, mode), o in zip(pts, gs):
        r = shear2.growth_run(D, m, gamma=gam, mode=mode,
                              amp=0.01, T=80.0)
        assert abs(o["ampmax"] - float(r["amps"].max())) < 1e-9
        assert o["vortmax"] == float(r["vorts"].max())


def test_growth_scan_zero_amp_stays_uniform():
    gs = shear3.growth_scan([(10.0, 0.5, 1.0, 4)], amp=0.0, T=40.0)
    assert gs[0]["ampmax"] <= 1e-9
    assert gs[0]["vortmax"] == 0
    assert gs[0]["t_cross"] is None


def test_parabolic_peak_refines():
    xs = np.arange(0.0, 1.01, 0.1)
    ys = 1.0 - (xs - 0.63) ** 2
    xp, yp, i = shear3.parabolic_peak(xs, ys)
    assert abs(xp - 0.63) < 1e-9
    assert i == 6


def test_parabolic_peak_edge_no_refinement():
    xp, yp, i = shear3.parabolic_peak([0.0, 0.1, 0.2],
                                      [3.0, 2.0, 1.0])
    assert xp == 0.0 and i == 0


def test_crossing_interpolates():
    xs = [0.2, 0.3, 0.4, 0.5]
    ys = [0.0, 0.5, 1.5, 0.5]
    assert abs(shear3.crossing(xs, ys, 1.0, +1) - 0.35) < 1e-12
    assert abs(shear3.crossing(xs, ys, 1.0, -1) - 0.45) < 1e-12
    assert shear3.crossing(xs, ys, 2.0, +1) is None


def test_vort_counts_uniform_zero():
    th = np.zeros((3, shear.LY, shear.LX))
    assert np.all(shear3.vort_counts(th) == 0)
