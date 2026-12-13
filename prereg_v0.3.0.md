<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.3.0 — Island boundary map + resonance test

Date: 2026-12-13. Frozen BEFORE the scored run. Follow-on to
v0.2.0's sharpest question, sharpened by external review
(out-of-sample stress testing, null baselines, explicit
falsification criteria, review-delta log — see
CHANGELOG_REVIEW.md).

v0.2.0 measured: noise-free instability is an island — large
m (>=5), moderate shear Delta ~0.5-1.0 (peak 0.75 at m=5,
0.5 at m=10), intermediate damping; Delta>=1.5 nothing
nucleates at m<=10. Questions: (1) where exactly is the
island boundary in (m, Delta, gamma)? (2) is the island
organized by a resonance matching condition
Delta_peak ~ c*sqrt(K/m)? (3) what drives entry vs exit —
does growth weaken smoothly at the edges, or is the
structure sharper?

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"heliosphere", "Kelvin-Helmholtz" are analogies for frequency
shear and phase winding at an interface. No claims about real
heliophysics or plasma. Resonance language below is about
the toy's slipping frequency vs inertial oscillation
frequency sqrt(K/m), nothing else.

## Model and readouts

Same strip and swing-equation dynamics as v0.2.0 (LX=96,
LY=24, K=1, eta=0 everywhere in v0.3.0). Island criterion,
frozen: mean vortex count per frame >= 1.0 (v0.2.0's C1
bar), jitter IC sigma0=0.1, T=120, record t=40..120 every
0.5, 4 trials/point. Delta_low(m) / Delta_high(m): linear
interpolation of vort(Delta) crossing 1.0 around the peak.
Delta_peak(m): argmax with parabolic refinement.
m_min(Delta): first crossing of 1.0 in m, interpolated in
log m. Growth protocol as v0.2.0 (x-uniform base state +
deterministic interface perturbation amp=0.01, T=80,
dt=0.05): ampmax, t_cross (envelope reaches 0.2), vortmax.

Numerical changes from v0.2.0, both guarded: (a) batched
grid runner shear3.run_grid / growth_scan, tested exactly
equivalent to shear2 paths at same initial conditions;
(b) island-map dt=0.1 (RK4) instead of 0.05, guarded by
Arm E same-jitter dt comparison (claim D13) and pilot
growth check (ampmax identical, t_cross shifts ~5%).
Growth arms keep dt=0.05.

Pilot (seeds 99xxx, grid-ranging / bar testability only,
never used to move a bar) found the mechanism is sharper
than the v0.2.0 reading: deterministic mode-4 growth at
m=5 is narrow-band in Delta (ampmax>=1 only at
Delta=0.45/0.50/0.55 of a 0.25..1.5 grid; stable at
Delta=0.75 where jitter-IC count peaks), and the unstable
mode band shifts up with Delta (m=5: modes 1-8 grow at
Delta=0.5, mode 16 stable; at Delta=0.75 modes 8/16 grow,
modes 1/2/4 stable; at Delta=0.4 and 1.1 no tested mode
grows). At m=10 mode-4 spikes at Delta=0.35/0.45/0.50/
0.75/1.05/1.10. Reading to test: the jitter-IC island is
the envelope of narrow (Delta, mode) resonance bands.
Pilot values cited only to show bars are testable; scored
run uses fresh seeds. Deterministic growth points are
seed-independent and will reproduce pilot values exactly
where they overlap — those claims are replication claims,
labelled as such.

## Design

Scored seed base 701 (FRESH); robustness re-run seed base
801, kept out of the package, values cited in the write-up
only. Stochastic arms 4 trials/point (v0.2.0 used 8; map
size traded against trials, per-trial values saved).
Amendment before any scored number was seen: trials
6 -> 4 and growth-arm m set trimmed (below) for compute
(shared-CPU quota); no bar, grid point in Arms A/B/D/E,
or claim changed.

### Arms
A. Island map: m in {2,3,4,5,7,10,15,20}, Delta 0.2..1.8
   step 0.1, gamma=1. Boundaries, peaks, m_min.
B. Gamma slices at island centres (5, 0.75) and (10, 0.5):
   gamma in {0.2,0.35,0.5,0.75,1,1.5,2,3}.
C. Growth scan: m in {3,5,7,10,15,20}, Delta
   0.25..1.5 step 0.05,
   mode 4. Spike structure vs m.
D. Mode spectrum: (m,Delta) in {(5,0.4),(5,0.5),(5,0.75),
   (5,1.1),(5,1.5),(10,0.35),(10,0.5),(10,0.75),(10,1.1)},
   modes {1,2,4,8,16,24,32}. Band shift and exit edge.
E. dt validation: (5,0.7),(5,0.8),(10,0.5),(3,0.9), same
   jitter, dt=0.05 vs 0.1.

Resonance test (Arm A peaks): fit Delta_peak = c/sqrt(m)
(K=1) on m in {3,4,5,7} only; predict held-out
m in {10,15,20}. Alternatives fitted the same way:
c/m and constant. Null baseline: 200 label shuffles of
peaks vs m, refit sqrt model, compare held-out RMSE.
Falsification, stated in advance: the resonance reading is
rejected if held-out max error of the sqrt model exceeds
0.15 in Delta, or if either alternative beats it on
held-out RMSE, or if >=5% of label shuffles fit held-out
as well. m=2 excluded from the fit (island marginal in
v0.2.0); its peak is reported descriptively.

Each arm discriminates: A bounds the island and supplies
peaks; B tests whether the damping window holds at both
centres; C separates narrow-band resonance from smooth
growth weakening; D tests band shift (entry) vs band exit
(restabilization mechanism); E guards the dt change.

## Frozen claims

- D1 (restabilization): vort(m, Delta=1.5) <= 0.5 AND
  vort(m, Delta=1.8) <= 0.5 for every m in the map.
  v0.2.0: <=0.03 at m<=10; m=15/20 untested — risky.
- D2 (no low-shear island): vort(m, Delta=0.2) <= 0.5 for
  every m. (Locked state exists below Delta=K/6=0.167;
  0.2 is just above depinning.)
- D3 (island nonempty): vort_peak(m) >= 1.0 for all
  m >= 4. m=4/15/20 untested — risky.
- D4 (peak falls with m): Delta_peak(5) > Delta_peak(10)
  > Delta_peak(20). v0.2.0 grid: 0.75 > 0.5.
- D5 (resonance held-out accuracy): sqrt model fitted on
  m in {3,4,5,7} predicts Delta_peak at m in {10,15,20}
  with max error <= 0.15.
- D6 (resonance beats alternatives): sqrt held-out RMSE
  < c/m RMSE AND < constant RMSE.
- D7 (shuffle null): <=5% of 200 label shuffles achieve
  held-out RMSE <= observed sqrt RMSE.
- D8 (narrow-band growth; replication of pilot structure):
  at m=5, mode 4, number of Delta grid points (0.25..1.5
  step 0.05) with ampmax >= 1 is between 1 and 8 of 26.
  Pilot: 3.
- D9 (growth centre vs outside; replication): ampmax
  (5, 0.5) >= 1 AND ampmax(5, 0.25) <= 0.05 AND
  ampmax(5, 1.5) <= 0.05. Pilot: 3.93 / 0.010 / 0.015.
- D10 (mode band shifts up; replication): at m=5,
  Delta=0.5 mode 4 grows (ampmax>=1) and mode 16 stable
  (<=0.05); at Delta=0.75 mode 4 stable and mode 16
  grows. Pilot/v0.2.0: exact.
- D11 (exit edge, all modes): at m=5, Delta=1.5, every
  mode in {1,2,4,8,16,24,32} has ampmax <= 0.05.
  Pilot: nothing grows at 1.1 up to mode 16; 1.5 and
  modes 24/32 untested — risky. If short modes grow here,
  exit is band migration past the tested spectrum, not
  restabilization of every mode.
- D12 (gamma window at both centres): at (5,0.75) and
  (10,0.5): vort(gamma=2) <= 0.5 AND vort(gamma=0.5)
  >= 2.0 AND vort(gamma=0.2) < vort(gamma=0.5).
  v0.2.0 at (5,0.5): 0.00 / 15.28 / 0.25.
- D13 (dt validation): |vort_dt0.1 - vort_dt0.05| <=
  0.3*vort_dt0.05 + 0.2 at all four Arm E points, same
  jitter.
- D14 (first spike falls with m): first Delta with
  mode-4 ampmax >= 1 satisfies first(10) < first(5) AND
  first(20) <= first(10). Pilot: 0.35 < 0.45; m=20
  untested — risky.
