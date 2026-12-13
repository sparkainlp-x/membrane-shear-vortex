<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.3.0 — Island boundary map + resonance test

**Score: 13/14 claims PASS** (scored seed base 701, 4
trials/point stochastic arms). D1 FAILS honestly (below).
Robustness seed base 801: 14/14 (D1 passes there — m=10,
Delta=1.8 tail 0.472 vs scored 0.503, i.e. the tail sits
right at the bar; peaks 0.91/0.83/0.78/0.65/0.60/0.50/0.44
for m=3..20, sqrt c=1.658, held-out RMSE 0.068, shuffle
0/200; boundaries within ~0.02 of scored except m=15
Delta_high 0.88 vs 1.04). Local only — not
pushed. Deterministic growth arms are seed-independent and
reproduce pilot values where they overlap (replication
claims D8-D10). Same-seed determinism of the grid runner is
unit-tested; full byte-identical re-run not repeated for
compute (shared-CPU quota), stated plainly.

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"heliosphere", "Kelvin-Helmholtz" are analogies for frequency
shear and phase winding at an interface. No claims about real
heliophysics or plasma. "Resonance" is the toy's slipping
frequency matching its inertial oscillation frequency
sqrt(K/m). Island = mean vortex count >= 1.0/frame under the
frozen protocol (jitter IC, T=120, record 40..120); boundary
positions are protocol-dependent readings, not critical
exponents. 4 trials/point: per-trial values in JSON,
boundary interpolation jitter is O(0.05) in Delta.

## Island boundary map (Arm A, D2-D4 PASS, D1 FAIL)

Vortex count/frame at eta=0, gamma=1 (rows m, columns
Delta = 0.2..1.8 step 0.1):

    m=2    0.00 0.01 0.00 0.00 0.00 0.00 0.00 0.23 0.63 0.83 0.32 0.39 0.08 0.00 0.04 0.02 0.02
    m=3    0.00 0.01 0.00 0.01 0.06 1.89 5.03 6.63 6.51 2.95 1.10 0.36 0.15 0.16 0.03 0.00 0.00
    m=4    0.00 0.01 0.00 0.11 3.95 7.02 8.51 9.75 7.07 2.10 0.82 0.16 1.82 0.26 0.10 0.01 0.19
    m=5    0.00 0.00 0.00 2.17 6.67 9.45 9.10 7.75 3.88 1.41 0.95 0.15 0.00 0.05 0.02 0.00 0.26
    m=7    0.00 0.05 0.31 6.56 8.76 9.51 6.80 3.56 1.62 1.13 0.28 0.68 0.08 0.22 0.15 0.07 0.02
    m=10   0.00 0.09 2.96 7.73 8.28 5.72 3.14 1.81 1.24 0.53 1.90 0.88 0.00 0.00 0.11 0.06 0.50
    m=15   0.00 0.22 2.98 5.24 3.17 2.51 1.34 1.05 1.39 0.33 0.21 0.30 0.01 0.04 0.42 0.29 0.05
    m=20   0.00 0.62 2.60 2.37 2.27 1.41 1.48 0.31 0.84 0.13 0.18 0.19 0.16 0.04 0.57 0.63 0.40

Boundary curves (vort crossing 1.0, interpolated) and peaks:

    m     Delta_low  Delta_peak  Delta_high  width  vort_peak
    2     --         1.08        --          --     0.85
    3     0.65       0.94        1.21        0.56   6.79
    4     0.52       0.88        1.19        0.66   9.81
    5     0.45       0.74        1.19        0.74   9.68
    7     0.41       0.67        1.12        0.70   9.65
    10    0.33       0.57        1.03        0.70   8.44
    15    0.33       0.50        1.04        0.71   5.24
    20    0.32       0.44        0.84        0.52   2.78

The whole island slides to lower shear as inertia rises:
both edges and the peak fall monotonically (m=3..20), width
roughly constant 0.56-0.74 until m=20. Peak height is
non-monotone in m (max at m=4-7, down to 2.78 at m=20).
m=2 never reaches the island criterion (peak 0.85 at
Delta~1.08); m_min(Delta) bottoms at ~2.05 near Delta=1.0
and rises toward both edges (7.68 at Delta=0.4, 2.85 at
Delta=1.2, no island at Delta<=0.3 or >=1.3 except an
isolated m=4 cell at Delta=1.4, vort 1.82 — a secondary
high-shear cell, see D1).

**D1 FAILS by 0.003.** Restabilization bar vort<=0.5 at
Delta=1.5 and 1.8 for every m: Delta=1.5 passes everywhere
(max 0.26), but m=10, Delta=1.8 measures 0.503 (per-trial
0.43-0.60 — a real low-level tail in every trial, not an
outlier). The high-shear side is not clean zero: tails of
0.2-0.5 persist at Delta=1.8 for m=5/10/20 and an isolated
cell (m=4, Delta=1.4, vort 1.82) sits outside the main
island. Bar not moved; reading: main island restabilizes,
with a secondary high-shear tail/cells at large m — the
same structure the growth arm sees as high-Delta spikes.

## Resonance test (D4-D7 PASS)

Delta_peak falls 0.94 -> 0.44 over m=3..20. Fit on
m in {3,4,5,7} only, held-out m in {10,15,20}:

    model   c      held-out RMSE  held-out max err
    c/sqrt(m) 1.695   0.054          0.065
    c/m       3.326   0.264          0.280
    const     0.809   0.310          0.369

Sqrt model predictions vs measured held-out peaks:
m=10: 0.536 vs 0.568; m=15: 0.438 vs 0.502; m=20: 0.379
vs 0.440 — all inside the frozen 0.15 tolerance, all
under-predicting by 0.03-0.06 (peak falls slightly slower
than 1/sqrt(m) at large m, or parabolic-peak bias grows as
the peak flattens). Label-shuffle null: 0 of 200 shuffles
fit held-out as well. Falsification criteria stated in the
prereg are not triggered: in the toy, the island peak is
organized by Delta_peak ~ 1.7*sqrt(K/m), out of sample.

## Mechanism: narrow resonance bands, mode band migration
## (Arms C/D, D8-D11, D14 PASS)

Deterministic mode-4 growth is narrow-band in Delta, not a
smooth weakening toward the edges. Spikes (ampmax>=1) on
Delta=0.25..1.5 step 0.05: m=3: {0.65,0.95,1.10};
m=5: {0.45,0.50,0.55} (3 of 26, D8); m=7: {0.30,0.40,
0.45,0.50,0.55,0.65,0.70}; m=10: {0.35,0.45,0.50,0.75,
1.05,1.10}; m=15: {0.25..0.45,0.80,0.90}; m=20: {0.25..
0.45,0.55,0.65,1.00,1.50}. First spike falls with m
(0.65 -> 0.45 -> 0.35 -> 0.25, D14). Between spikes the
same perturbation is stable (ampmax ~0.01-0.06) even inside
the jitter-IC island — e.g. m=5, Delta=0.75 mode 4 stable
while jitter count peaks there. The island is the envelope
of narrow (Delta, mode) bands; broadband jitter always
contains a resonant mode, a single prepared mode usually
does not.

Mode spectrum (Arm D) shows the band migrating up in mode
with Delta at m=5: Delta=0.4 nothing grows; Delta=0.5
modes 1-8 grow, 16/24/32 stable; Delta=0.75 modes 8/16
grow, 1/2/4 stable (D10); Delta=1.1 and 1.5 nothing grows
in modes 1-32 (D11) — at m=5 the exit is genuine
restabilization of every tested mode, band migration past
the spectrum excluded up to mode 32. At m=10 the picture
is broader: most modes grow at Delta=0.35/0.75/1.1
(including 24, and 32 at Delta=1.1), so the high-shear
tail at large m (D1) has deterministic growth behind it,
not just jitter transients.

Entry vs exit, decomposed: entry (low Delta) is the
lowest mode band reaching resonance as slipping frequency
rises; exit at moderate m is the band migrating to short
modes and dying (damping/lattice cutoff); at large m,
additional high-Delta bands keep a tail alive. Growth
rate does not fade smoothly at the island edges — at fixed
mode it switches on/off in narrow Delta bands.

## Gamma slices (Arm B, D12 PASS)

Vort vs gamma: (5,0.75): 0.39/0.07/4.71/10.13/8.50/0.03/
0.01/0.01 at gamma=0.2/0.35/0.5/0.75/1/1.5/2/3;
(10,0.5): 0.82/3.42/6.11/9.41/7.70/0.26/0.05/0.00. The
damping window peaks at gamma=0.75 at both centres and
closes hard by gamma=1.5; weak damping suppresses. Island
in gamma is roughly [0.5, 1] at these centres.

## dt validation (Arm E, D13 PASS)

Same-jitter vort at dt=0.05 vs 0.1 identical at all four
points (counts equal frame by frame; post-hoc trajectory
check: max phase difference 2e-6 rad at T=60). RK4 at
dt=0.1 is not a measurable error source here; dt=0.2
deviates slightly (post-hoc).

## Reading

The island is a resonance envelope: peak shear scales as
1.7*sqrt(K/m) out of sample, both boundaries slide down
with m at roughly constant width, and underneath, single
modes grow only in narrow Delta bands that migrate to
shorter wavelengths as shear rises. Restabilization at
high shear is real for the main island but incomplete at
large m (D1 FAIL, tail 0.503 at m=10/Delta=1.8), matching
deterministic high-Delta growth bands at m=10.

## Sharpest next follow-on

Fine (Delta, mode) band map at m=10-20 to locate the
high-shear tail bands and test whether spike Delta values
follow a harmonic matching series; stream-width ratio
(depinning threshold scales with half-width, so island
position should move with LY); drift-speed scaling inside
the island with the global-assignment tracker (v0.1.1
correction applied).
