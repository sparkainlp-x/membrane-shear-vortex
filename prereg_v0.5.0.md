<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.5.0 — Band-existence map

Date: 2026-12-13. Frozen BEFORE the scored run. Follow-on to
v0.4.0's sharpest question: sqrt(u_k) linear predicts band
positions (R^2=0.993) but not existence (E4 FAIL, held-out
m=7 onset u=0.70, high-u bands absent at m=7 on the coarse
Delta<=1.9 grid). What governs existence — m parity, mode
commensurability, damping gamma, strip width, band index?

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"heliosphere", "Kelvin-Helmholtz" are analogies for frequency
shear and phase winding at an interface. No claims about real
heliophysics or plasma. Existence below is a protocol reading
(amp=0.01 prepared mode, T=80, dt=0.05, ampmax>=1 within a
frozen u-window), not a critical exponent; narrow tongues
between grid points can be missed.

## Model and readouts

Same strip/dynamics as v0.2.0-v0.4.0 (LX=96, LY=24 unless
Arm D, K=1, gamma=1 unless Arm C, eta=0). Growth protocol
identical (x-uniform base state + deterministic interface
perturbation amp=0.01, T=80, dt=0.05; dt=0.1 creates spurious
bands, v0.4.0 pilot, never used for growth arms).

Predicted centres: frozen v0.4.0 pooled mode-4 clusters
u_k = [1.112, 1.501, 2.416, 2.907, 3.544, 4.472, 5.850,
6.708, 8.050, 8.431], k=0..9, u = Delta*sqrt(m).
EXISTENCE (frozen): band k exists in a row iff some grid
point with |u-u_k| <= 0.25 reaches ampmax >= 1. Sensitivity
to half-window 0.18/0.35 reported, not scored. Grid: u =
0.7,0.8,...,8.8 (step 0.1), Delta = u/sqrt(m), capped
Delta <= 2.8 (extends v0.4.0's Delta<=1.9 cap; centres whose
window lies wholly above the cap score absent-by-cap and are
flagged). Extra-band points: grow points (ampmax>=1) outside
every centre window.

Numerical change, guarded: C scanner shear5_scan.c (same
protocol/algebra, OpenMP over points) + ly-general shear5.py.
Equivalence ampmax vs shear4 at ly=24 tested
(test_shear5.py, tolerance 1e-4, membership exact); Arm G
re-tests dt=0.025 vs 0.05 membership in Python.

Pilot (grid-ranging / bar testability only): Arms A+B rows
(m in {6,7,8,9,12} x modes {4,8}, full u grid) were computed
in pilot; deterministic, so scored values reproduce them
exactly — claims on A+B are REPLICATION claims, labelled.
Pilot existence (half-window 0.25), mode 4:
m=6: 1110001000; m=7: 1111111100; m=8: 1100000100;
m=9: 1110100110; m=12: 1111001010. Mode 8 identical except
m=6 (1111001100). Pilot findings: existence count is
strongly non-monotone in m (m=7 rich, 8/10; m=8 sparse,
3/10 — the coarse v0.4.0 grid missed m=7's narrow/high
bands, Delta up to 2.46); ampmax is bimodal (grow >=1.05,
stable <=0.06, no near-threshold points in A+B); extra-band
grow points outside all windows are common (e.g. m=6 mode 4
grow u=4.0,5.1,6.1). Arms C-H are unmeasured true tests.
Held-out predictions (Arm F) frozen below from neighbour
majority over pilot + v0.4.0 patterns (m=10: 1110101000,
m=15: 1101100100 coarse grid).

Falsification, stated in advance: the "existence is governed
by m through u-scaling alone" reading is already dead if
F2/F3 replicate (non-monotone, parity-split counts). The
neighbour-majority existence rule is rejected if F9 or F10
scores < 6/10. Damping-governs is rejected if F6 fails;
width-governs if F7 fails; shared-skeleton across modes if
F8 fails.

## Design

Scored seed base 1101; robustness seed base 1201 kept out of
the package (stochastic Arm H re-run; deterministic arms
identical). Deterministic growth points cached in
/tmp/shear_v050_cache.json keyed (m,Delta,gamma,mode,ly);
cached values are exact scanner outputs.

### Arms
A. Existence map mode 4: m in {6,7,8,9,12}, u grid above.
B. Existence map mode 8: same m, same grid.
C. Gamma: m=8, mode 4, gamma in {0.5,0.75,1.25,1.5},
   u=0.7..6.8 step 0.1 (gamma=1 row from Arm A, same subset
   for count comparisons).
D. Strip width: m=8, mode 4, ly in {16,32}, u=0.7..6.8
   step 0.1 (ly=24 row from Arm A subset). Locked-state
   threshold Delta<=K/6 at ly=24 (half-width 12) scales
   inversely with half-width: ly=16 -> K/4, ly=32 -> K/8.
E. Modes: m=8 modes {3,6,12}, m=12 mode 3; u step 0.2,
   Delta<=2.8. Existence vs mode-4 row of same m.
F. Held-out m: m in {11,14} mode 4, m=11 mode 8; full
   u grid. Frozen predictions:
   m=11 mode 4: 1110101100; m=14 mode 4: 1111101000;
   m=11 mode 8: 1110101100 (same as mode 4).
G. dt guard: 6 Arm A points (mix grow/stable incl. m=7
   high band) at dt=0.025 vs dt=0.05 membership (Python).
H. Jitter link: vort (shear3.run_grid, dt=0.1 counts as
   v0.4.0 Arm C, T=120, 8 trials, seed 1101) at m=8,
   Delta=0.5 (inside existent low band) vs Delta=1.0
   (absent-centre region k=2/3, u=2.83).

## Frozen claims

- F1 (dt guard): membership (ampmax>=1) at dt=0.025 agrees
  with dt=0.05 at 6/6 Arm G points.
- F2 (non-monotone existence; replication): mode-4 count
  satisfies count(7) >= count(8)+3 AND count(12) >
  count(8). Pilot: 8, 3, 6.
- F3 (parity split; replication/descriptive): mean mode-4
  count over odd m in {7,9} exceeds mean over even m in
  {6,8,12} by >= 2. Pilot: 7.0 vs 4.33.
- F4 (mode skeleton; replication): mode-8 existence agrees
  with mode-4 in >= 45/50 cells over Arms A+B. Pilot: 48/50.
- F5 (band index; replication): k=0 exists in all 10 A+B
  rows, AND k>=8 exists only in rows with m>=9.
- F6 (damping governs): at m=8 mode 4 (u<=6.8 subset),
  count(gamma=0.75) > count(gamma=1.0) AND
  count(gamma=1.5) < count(gamma=1.0) AND
  count(gamma=0.5) <= count(gamma=0.75).
  (v0.3.0 gamma window peaks 0.75, closes by 1.5.)
- F7 (strip width governs): first grow u satisfies
  u_first(ly=32) <= u_first(ly=24) <= u_first(ly=16), AND
  existence pattern (u<=6.8 centres k<=7) differs from
  ly=24 by >= 2 cells for at least one of ly=16/32.
- F8 (mode commensurability): each Arm E row's existence
  agrees with same-m mode-4 row in >= 6/10 cells.
- F9 (held-out m=11): predicted pattern 1110101100 scores
  >= 6/10 cells correct (mode 4).
- F10 (held-out m=14): predicted pattern 1111101000 scores
  >= 6/10 cells correct (mode 4).
- F11 (jitter link, fresh seed): vort(m=8,Delta=0.5) >
  vort(m=8,Delta=1.0) + 0.5 (8 trials, seed 1101).
- F12 (centres not sufficient; replication): >= 5 extra-band
  grow points (outside all centre windows) across Arm A
  mode-4 rows. Pilot: many (m=6 alone: u=4.0,5.1,6.1).
