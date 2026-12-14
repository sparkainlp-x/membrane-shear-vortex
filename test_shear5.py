# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for shear5.py / shear5_scan.c — ly-general growth
scan equivalence vs shear4 at ly=24, perturbation/base-state
equivalence, existence-window extraction, C scanner
equivalence. Short runs only; scored values live in
results_v0.5.0.json."""

import os
import subprocess
import tempfile

import numpy as np

import shear2
import shear3
import shear4
import shear5

HERE = os.path.dirname(os.path.abspath(__file__))


def test_perturbation_ly24_matches_shear2():
    a = shear2.interface_perturbation(4, 0.01)
    b = shear5.interface_perturbation_ly(4, 0.01, 24)
    assert np.max(np.abs(a - b)) < 1e-15


def test_base_states_ly24_matches_shear3():
    ds = [0.5, 1.05]
    ms = [8.0, 10.0]
    gs = [1.0, 0.75]
    r1, v1 = shear3._base_states(ds, ms, gs, dt=0.05)
    r2, v2 = shear5.base_states(ds, ms, gs, 24, dt=0.05)
    assert np.max(np.abs(r1 - r2)) < 1e-12
    assert np.max(np.abs(v1 - v2)) < 1e-12


def test_growth_scan_ly24_matches_shear4():
    pts = [(8.0, 0.5, 1.0, 4), (8.0, 0.8, 1.0, 4)]
    a = shear4.growth_scan_fast(pts, amp=0.01, T=80.0, dt=0.05)
    b = shear5.growth_scan_ly(pts, ly=24, amp=0.01, T=80.0,
                               dt=0.05)
    for x, y in zip(a, b):
        assert abs(x["ampmax"] - y["ampmax"]) < 1e-6
        assert x["t_cross"] == y["t_cross"]


def test_existence_window():
    us = [1.0, 1.1, 1.2, 2.4, 2.5]
    amps = [0.01, 3.0, 0.02, 0.5, 0.6]
    ex = shear5.existence(us, amps, centres=[1.112, 2.416],
                          half_window=0.25)
    assert ex[0][0] is True and ex[0][1] == 3.0
    assert ex[1][0] is False and ex[1][1] == 0.6
    # Empty window -> absent, max 0.
    ex2 = shear5.existence(us, amps, centres=[8.431],
                           half_window=0.25)
    assert ex2[0] == (False, 0.0)


def test_c_scanner_matches_python():
    pts = [(8.0, 0.5, 1.0, 4, 24), (8.0, 0.8, 1.0, 4, 24),
           (8.0, 0.5, 1.0, 4, 16)]
    with tempfile.TemporaryDirectory() as td:
        exe = os.path.join(td, "shear5_scan")
        subprocess.run(
            ["gcc", "-O3", "-march=native", "-fno-math-errno",
             "-fopenmp", "-o", exe,
             os.path.join(HERE, "shear5_scan.c"), "-lm"],
            check=True, capture_output=True)
        inp = "\n".join(f"{m} {D} {g} {mode} {ly}"
                        for m, D, g, mode, ly in pts)
        out = subprocess.run([exe], input=inp, capture_output=True,
                             text=True, check=True,
                             env=dict(os.environ, OMP_NUM_THREADS="2"))
    lines = out.stdout.strip().splitlines()
    assert len(lines) == len(pts)
    for (m, D, g, mode, ly), line in zip(pts, lines):
        f = line.split()
        amp_c = float(f[5])
        ref = shear5.growth_scan_ly([(m, D, g, mode)], ly=ly,
                                     amp=0.01, T=80.0, dt=0.05)[0]
        assert abs(amp_c - ref["ampmax"]) < 1e-4, (pts, line, ref)
        assert (amp_c >= 1.0) == (ref["ampmax"] >= 1.0)
