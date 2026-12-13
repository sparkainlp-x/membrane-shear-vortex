# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for validate_v011.py — corrected metrics, tracker
replication/validation, symmetry transforms, censoring."""

import numpy as np

import shear
from shear import LX, LY, run, track, vortices
from validate_v011 import (censoring_analysis, corrected_metrics,
                           detections, global_track, greedy_track,
                           reflect_x_dets, reflect_y_neg_dets, run_fast,
                           synthetic_field, synthetic_frames)


def test_branch_cut_metrics():
    # Interface jumps clustered near +/-pi: same angular direction,
    # ordinary std huge, circular variance and gradient small.
    th = np.zeros((LY, LX))
    phi = np.where(np.arange(LX) % 2 == 0, np.pi - 0.05, -np.pi + 0.05)
    th[LY // 2] = phi
    m = corrected_metrics(th[None])
    assert m["rough_std"] > 3.0
    assert m["circ_var"] < 0.01
    assert m["grad_G"] < 0.2
    assert m["frac_near_cut"] == 1.0


def test_corrected_metrics_uniform():
    m = corrected_metrics(np.zeros((3, LY, LX)))
    assert m["vort"] == 0 and m["rough_std"] == 0
    assert m["circ_var"] == 0 and m["grad_G"] == 0 and m["r_int"] == 1


def test_run_fast_identical_to_shear_run():
    f1, _ = run(np.random.default_rng(11), delta=2.0, T=30.0,
                record_from=10.0, rec_every=0.25)
    f2 = run_fast(np.random.default_rng(11), 2.0, T=30.0,
                  record_from=10.0, rec_every=0.25)
    assert np.array_equal(f1, f2)


def test_recording_frame_counts_exact():
    for rec, expect in [(0.1, 201), (0.25, 81), (0.5, 41)]:
        frames = run_fast(np.random.default_rng(11), 2.0, T=60.0,
                          record_from=40.0, rec_every=rec)
        assert len(frames) == expect


def test_synthetic_field_windings():
    th = synthetic_field([(11.5, 40.5, 1), (11.5, 70.5, -1)])
    v = vortices(th)
    assert v[11, 40] == 1 and v[11, 70] == -1
    assert np.sum(np.abs(v)) == 2


def test_greedy_replicates_shear_track():
    frames, _ = run(np.random.default_rng(5), delta=2.0, T=80.0,
                    record_from=40.0, rec_every=0.25)
    ref = track(frames)
    mine = greedy_track(detections(frames))
    assert mine["vx_pos"] == ref["vx_pos"]
    assert mine["vx_neg"] == ref["vx_neg"]
    assert mine["lifetime_mean"] == ref["lifetime_mean"]
    assert mine["n_tracks_completed"] == ref["n_tracks"]


def test_global_track_known_speed_and_seam():
    frames = synthetic_frames(
        [[(11.5, (93.5 + k) % LX, 1), (11.5, (30.5 + k) % LX, -1)]
         for k in range(10)])
    g = global_track(detections(frames))
    assert g["vx_pos"] == 4.0 and g["vx_neg"] == 4.0


def test_reflection_transforms_match_fields():
    frames, _ = run(np.random.default_rng(5), delta=2.0, T=60.0,
                    record_from=40.0, rec_every=0.25)
    dets = detections(frames)
    idx = (-np.arange(LX)) % LX
    assert reflect_x_dets(dets) == detections(frames[:, :, idx])
    assert reflect_y_neg_dets(dets) == detections(-frames[:, ::-1, :])


def test_censoring_categories():
    # Pair present frames 5..11 of 16: fully observed.
    sched = [[(11.5, 40.5, 1), (11.5, 60.5, -1)] if 5 <= k <= 11
             else [] for k in range(16)]
    g = greedy_track(detections(synthetic_frames(sched)))
    c = censoring_analysis(g["tracks"], g["n_frames"], 0.25)
    assert c["fully_observed"]["n"] == 2
    assert c["start_present_died"]["n"] == 0
    assert c["end_surviving"]["n"] == 0
    # Pair present from frame 0 to end: start-and-end censored.
    sched = [[(11.5, 40.5, 1), (11.5, 60.5, -1)]] * 6
    g = greedy_track(detections(synthetic_frames(sched)))
    c = censoring_analysis(g["tracks"], g["n_frames"], 0.25)
    assert c["start_and_end"]["n"] == 2
    assert c["completed_as_reported"]["n"] == 0


def test_ambiguous_match_order_dependence():
    frames = synthetic_frames([
        [(11.5, 40.5, 1), (11.5, 70.5, -1)],
        [(11.5, 38.5, 1), (11.5, 42.5, 1),
         (11.5, 70.5, -1), (11.5, 80.5, -1)],
    ])
    dets = detections(frames)
    assert greedy_track(dets)["vx_pos"] == -8.0
    assert greedy_track(dets, order="rtl")["vx_pos"] == 8.0
