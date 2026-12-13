<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.4.0 — Fine (Delta, mode) band map + harmonic matching

Date: 2026-12-13. Frozen BEFORE the scored run. Follow-on to
v0.3.0's sharpest question: fine (Delta, mode) band map at
m=10-20, harmonic matching series for spike Delta values,
drift scaling with the global-assignment tracker.

v0.3.0 measured: island peak Delta_peak ~ 1.7*sqrt(K/m) out
of sample; deterministic single-mode growth is narrow-band
in Delta, mode band migrates up with Delta; large-m
high-shear tail (m=10, Delta=1.8 vort 0.503, D1 FAIL).
Questions: (1) where exactly are the growth bands in
(Delta, mode) at m=5/10/20, and do band centres follow a
series in u = Delta*sqrt(m) that predicts held-out m?
(2) is the high-shear tail a high-mode band or low/mid-mode?
(3) drift vs Delta inside the island with the corrected
global tracker (v0.1.1)?

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"heliosphere", "Kelvin-Helmholtz" are analogies for frequency
shear and phase winding at an interface. No claims about real
heliophysics or plasma. "Harmonic matching" below is about
the toy's slipping frequency vs inertial oscillation
frequency sqrt(K/m), nothing else.

## Model and readouts

Same strip and swing-equation dynamics as v0.2.0/v0.3.0
(LX=96, LY=24, K=1, gamma=1, eta=0 everywhere). Growth
protocol as v0.2.0/v0.3.0 (x-uniform base state +
deterministic interface perturbation amp=0.01, T=80,
dt=0.05): ampmax, t_cross, vortmax. Spike band = contiguous
Delta interval with ampmax >= 1, edges linearly interpolated
(shear4.spike_bands). Band centre u = centre_Delta*sqrt(m).
Slip rate Omega(Delta, m) = mean unwrapped interface-jump
rotation rate of the base state (shear4.slip_rate).
Drift: jitter IC sigma0=0.1, T=120, record 40..120 every
0.25, 8 trials/point, global-assignment tracker
(validate_v011.global_track, birth_cost=4.5, radius=4).

Numerical changes, guarded: lean force in shear4 (2 sin
arrays instead of 4; matches shear3 force to ~1e-15, ampmax
equivalence tested). Scored dt=0.05 for growth arms: pilot
found dt=0.1 creates spurious bands (m=5, mode 4,
Delta=0.80/1.05/1.75 spike at dt=0.1 with ampmax
3.69/1.53/3.17, stable at dt=0.05 and dt=0.025 which agree
to 0.001) — RK4 phase error shifts the narrow resonance.
Arm E re-tests dt=0.025 vs 0.05 membership. Jitter tail arm
uses dt=0.1 grid runner (v0.3.0 Arm E validated for counts).

Pilot (grid-ranging / bar testability only, never used to
move a bar): band rows mode 4 at m=5/10/20, mode 8 at
m=5/10/20, mode 16 at m=10, mode 2 at m=5 (Delta
0.20..1.90 step 0.05, dt=0.05); drift at the 6 Arm D points
(seed 99xxx). Pilot found: band count mode 4 grows with m
(2/5/7 bands at m=5/10/20); first-band low edge collapses
in u (0.92/0.99/0.95); pooled mode-4 band centres (excluding
the broad merged m=20 first band, width_u=1.23) cluster in u
at [1.112, 1.501, 2.416, 2.907, 3.544, 4.472, 5.850, 6.708,
8.050] (cluster gap 0.35), sqrt(u_k) linear in band index k
with R^2=0.996; high bands shared across modes at fixed m
(m=10 centre Delta=1.075 modes 4/8/16, 1.85 modes 4/8 not
16; m=20 centre 1.80 modes 4/8); drift symmetric, magnitude
non-monotone in Delta at m=5 (1.63/0.65/1.58 at
Delta=0.5/0.75/1.0, pilot seed). Deterministic growth
points are seed-independent and will reproduce pilot values
exactly where they overlap — those claims are replication
claims, labelled as such. Held-out m=7/15, tail modes
24/32/40, and fresh-seed stochastic arms are the true tests.

## Design

Scored seed base 901 (FRESH); robustness re-run seed base
1001, kept out of the package, values cited in the write-up
only. Deterministic arms are seed-independent (identical in
robustness); robustness re-runs the stochastic arms (C
jitter, D drift) on seed 1001.

### Arms
A. Band map: m in {5,10,20}, modes {2,4,8,16}, Delta
   0.20..1.90 step 0.05 (35 values), dt=0.05. Bands per row.
B. Held-out m: m in {7,15}, mode 4, same Delta grid.
   Predicted centres Delta = u_k/sqrt(m) from the frozen
   pilot cluster list above.
C. Tail: deterministic m in {10,20}, modes {24,32,40},
   Delta {1.4,1.5,1.6,1.7,1.8}; jitter vort at
   (10,1.8), (20,1.8), (10,1.5), 8 trials, dt=0.1 grid.
D. Drift: (m,Delta) in {(5,0.5),(5,0.75),(5,1.0),(10,0.5),
   (10,0.75),(20,0.45)}, 8 trials, global tracker.
E. dt guard: 12 band points (incl. the three dt=0.1-spurious
   points) at dt=0.025 vs scored dt=0.05 membership.

Harmonic/scaling test: pooled mode-4 centres from Arm A
(exclude width_u > 0.6 merged bands), clustered with gap
0.35 in u; sqrt(u_k) vs k linear fit R^2. Held-out scoring
(Arm B): prediction hit = predicted centre inside an
observed band expanded by +-0.05 in Delta; recall = observed
band (width_u <= 0.6) with a predicted centre within
+-0.08 in Delta of its centre. Falsification, stated in
advance: the u-scaling/harmonic reading is rejected if
held-out onset edges fall outside u in [0.85,1.05] (E4), or
pooled held-out hit rate < 0.5 (E5), or pooled recall
< 0.6 (E6). The tail is high-mode if any mode >= 24 grows
at (10,1.8) (E8 fails). Drift symmetry is rejected if E10
fails at any point.

Each arm discriminates: A maps bands and supplies centres;
B tests scaling out of sample in m; C separates high-mode
tail from low/mid-mode band + jitter; D tests drift
symmetry/trend with the corrected tracker; E guards dt.

## Frozen claims

- E1 (dt guard): spike/stable membership (ampmax>=1) at
  dt=0.025 agrees with dt=0.05 at >= 11 of 12 Arm E points,
  and the three dt=0.1-spurious points (5, mode4,
  Delta=0.80/1.05/1.75) are stable (ampmax<=0.1) at both.
- E2 (band count grows with m; replication): mode-4 band
  count satisfies count(5) < count(10) < count(20).
  Pilot: 2 < 5 < 7.
- E3 (onset collapse; replication): first mode-4 band low
  edge u_lo = Delta_lo*sqrt(m) in [0.85,1.05] for
  m=5/10/20. Pilot: 0.92/0.99/0.95.
- E4 (onset held-out): same for m=7/15 (Arm B, unmeasured).
- E5 (held-out prediction hit rate): pooled over m=7/15,
  >= 0.5 of predicted centres in Delta [0.2,1.9] land in
  an observed mode-4 band expanded +-0.05.
- E6 (held-out recall): pooled over m=7/15, >= 0.6 of
  observed mode-4 bands with width_u <= 0.6 have a
  predicted centre within +-0.08 Delta of band centre.
- E7 (harmonic series; replication/descriptive): pooled
  Arm A mode-4 clusters (frozen rule above) give
  sqrt(u_k) vs k linear R^2 >= 0.95. Pilot: 0.996.
- E8 (tail is low/mid-mode): at (10, Delta=1.8) mode 4 and
  mode 8 ampmax >= 1 (replication) AND modes 16/24/32/40
  ampmax <= 0.1 (16 replication, 24/32/40 unmeasured —
  risky). At (20,1.8) mode 4 ampmax >= 1 (replication).
- E9 (tail jitter persists, fresh seed): vort(10,1.8) in
  [0.15,0.9] AND vort(10,1.5) <= 0.5. v0.3.0 seed 701:
  0.503 / 0.06.
- E10 (drift symmetry + direction): at all 6 Arm D points,
  vx_pos > 0.2, vx_neg < -0.2, and
  |vx_pos + vx_neg| <= 0.2 * mean(|vx_pos|,|vx_neg|).
  Pilot asymmetry <= 5% everywhere.
- E11 (drift non-monotone at m=5): mean |vx| at Delta=0.75
  < 0.7 * min(mean |vx| at 0.5, at 1.0). Pilot:
  0.65 vs 1.63/1.58.
- E12 (shared high bands; replication): m=10 modes 4/8/16
  each have a band containing Delta=1.075 with centres
  pairwise within 0.03; m=20 modes 4/8 each have a band
  containing Delta=1.80 with centres within 0.03.
- E13 (mode migration; replication): m=10 mode-16 first
  band width in Delta > mode-4 first band width, AND
  mode 16 has no band centre > 1.2 while mode 4 does.
  Pilot widths 0.514 vs 0.075.
