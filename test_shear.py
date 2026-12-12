# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for shear.py — geometry, winding, tracking, controls."""

import numpy as np

import shear
from shear import run, summarize, track, vortices, wrap, LX, LY


def test_uniform_phase_no_vortices():
    th = np.zeros((LY, LX))
    assert np.sum(np.abs(vortices(th))) == 0


def test_single_vortex_winding():
    y, x = np.mgrid[0:LY, 0:LX]
    th = np.arctan2(y - LY / 2 + 0.5, x - LX / 2 + 0.5)
    v = vortices(th)
    # +1 at the core plaquette; a compensating -1 sits at the
    # periodic seam because the test field itself is not periodic.
    assert v[LY // 2 - 1, LX // 2 - 1] == 1
    assert np.sum(v > 0) == 1


def test_antivortex_winding():
    y, x = np.mgrid[0:LY, 0:LX]
    th = -np.arctan2(y - LY / 2 + 0.5, x - LX / 2 + 0.5)
    v = vortices(th)
    assert v[LY // 2 - 1, LX // 2 - 1] == -1
    assert np.sum(v < 0) == 1


def test_wrap_range():
    a = wrap(np.linspace(-10, 10, 1001))
    assert np.all(a >= -np.pi) and np.all(a < np.pi)


def test_zero_shear_no_vortices():
    rng = np.random.default_rng(7)
    frames, _ = run(rng, delta=0.0, T=60.0, record_from=20.0)
    assert summarize(frames)["vort"] <= 0.5


def test_shear_with_noise_makes_vortices():
    rng = np.random.default_rng(7)
    frames, _ = run(rng, delta=2.0, T=80.0, record_from=30.0)
    assert summarize(frames)["vort"] >= 2.0


def test_deterministic_same_seed():
    f1, _ = run(np.random.default_rng(3), delta=1.0, T=30.0, record_from=10.0)
    f2, _ = run(np.random.default_rng(3), delta=1.0, T=30.0, record_from=10.0)
    assert np.array_equal(f1, f2)


def test_track_moving_vortex():
    frames = []
    for k in range(6):
        y, x = np.mgrid[0:LY, 0:LX]
        frames.append(np.arctan2(y - LY / 2 + 0.5, x - (40 + k) + 0.5))
    tr = track(np.array(frames), dt_rec=0.25)
    assert tr["vx_pos"] > 2.0  # 1 site per 0.25 time = 4 sites/t
