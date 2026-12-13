# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for shear4.py — lean force equivalence, fast growth
scan equivalence vs shear3, slip rate regimes, spike-band
extraction. Short runs only; scored values live in
results_v0.4.0.json."""

import numpy as np

import shear3
import shear4


def test_lean_force_matches_grid_force():
    rng = np.random.default_rng(11)
    th = rng.normal(0, 1.0, (5, 24, 96))
    om = shear3._omega_rows([0.5, 0.75, 1.0, 0.3, 1.8])[:, :, None]
    ref = shear3._force_grid(th, om)
    new = shear4._force_lean(th, om)
    assert np.max(np.abs(ref - new)) < 1e-12


def test_growth_scan_fast_matches_shear3():
    pts = [(5.0, 0.5, 1.0, 4), (5.0, 0.8, 1.0, 4),
           (10.0, 1.05, 1.0, 4)]
    a = shear3.growth_scan(pts, amp=0.01, T=80.0, dt=0.05)
    b = shear4.growth_scan_fast(pts, amp=0.01, T=80.0, dt=0.05)
    for x, y in zip(a, b):
        assert abs(x["ampmax"] - y["ampmax"]) < 1e-6
        assert x["vortmax"] == y["vortmax"]


def test_growth_scan_fast_zero_amp_stays_uniform():
    gs = shear4.growth_scan_fast([(10.0, 0.5, 1.0, 4)], amp=0.0,
                                 T=40.0, dt=0.05)
    assert gs[0]["ampmax"] <= 1e-9
    assert gs[0]["vortmax"] == 0
    assert gs[0]["t_cross"] is None


def test_slip_rate_locked_vs_slipping():
    # Locked state exists for Delta <= K/6 = 0.167: no slip.
    assert abs(shear4.slip_rate(0.1, 5.0)) < 0.01
    # Deep slipping: jump rotation rate approaches Delta.
    assert abs(shear4.slip_rate(1.8, 5.0) - 1.8) < 0.05
    # Monotone in Delta across the depinning region.
    rates = [shear4.slip_rate(D, 10.0) for D in [0.3, 0.5, 0.75, 1.0]]
    assert all(rates[i] < rates[i + 1] for i in range(3))


def test_spike_bands_interpolates_edges():
    ds = [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5]
    a = [0.01, 0.5, 3.9, 3.8, 0.5, 0.01, 2.0]
    bands = shear4.spike_bands(ds, a, level=1.0)
    assert len(bands) == 2
    lo, hi, cen = bands[0]
    assert 0.25 < lo < 0.3 and 0.35 < hi < 0.4
    assert abs(cen - 0.5 * (lo + hi)) < 1e-12
    # Band touching the grid edge keeps the edge.
    assert bands[1][1] == 0.5


def test_spike_bands_empty_when_stable():
    assert shear4.spike_bands([0.2, 0.3], [0.01, 0.02]) == []
