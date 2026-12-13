<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Review-delta log — external review corrections

Paired before/after record for every measurement correction
driven by external review, so each fix is auditable: metric,
value before, value after, root cause, triggering critique,
and where the correction was measured. No v0.1.0 number was
rewritten in place; corrected readings are adopted in later
versions' preregs, and the original results files stand as
the historical record.

## 2026-12-12 — v0.1.1 validation of v0.1.0 readings

Trigger: external code/methodology review of v0.1.0
(commit `34bed0a8`), adjudicated by measurement on the real
code in `validate_v011.py` / `results_v0.1.1_validation.md`
(seeds 301 scored / 401 robustness, 8 trials/point, same
offsets as v0.1.0; `shear.py` imported read-only).

### R1 — Interface roughness / "scalloping" correlation (C3/C4): WEAKENS

- Before: roughness = std of wrapped interface jumps;
  corr(vort, roughness) across the Delta sweep r = 0.990
  (both seed bases). Reading: "scalloping tracks vortex
  count in lockstep."
- After: circular variance V = 1 - R_int, r = 0.830;
  spatial gradient G = rms wrapped neighbour difference of
  the interface jump, r = 0.801 (robustness 0.830 / 0.800).
  Both corrected metrics saturate/decline after Delta ~ 1
  (G 0.571 -> 0.548, V 0.286 -> 0.216 at Delta = 3) while
  vort rises 5.08 -> 6.65. Corrected reading: interface
  phase dispersion rises at onset, then saturates; no
  geometric contour was measured, so "scalloping" is
  retired as a geometric claim.
- Root cause: branch cut. Ordinary std treats wrapped
  angles near -pi and +pi as far apart; as shear grows the
  near-branch-cut fraction grows (0 -> 0.166 of sites with
  |jump| > 2.5), inflating std independently of spatial
  deformation.
- What stands: deformation is real (G 0.397 -> 0.557,
  1.40x, Delta 0 -> 2; V 0.050 -> 0.244, 4.9x; R_int
  0.950 -> 0.756). C3's coherence part unchanged.
- Affected: v0.1.0 C3 (roughness part), C4. README v0.1.1
  note carries the corrected reading.

### R2 — Vortex drift sign-speed asymmetry (C5/C6 magnitudes): ARTIFACT

- Before: greedy nearest-neighbour tracker at Delta = +2:
  vx(+) = +1.78, vx(-) = -4.38 sites/time, asymmetry ratio
  2.46. Reading: sign-dependent drift speeds (flagged in
  v0.1.0 as possibly tracker bias, unseparated).
- After: same detections, greedy right-to-left:
  vx(+) = +4.39, vx(-) = -1.82 — the fast sign flips with
  processing order. Global assignment (birth/death cost
  4.5): vx(+) = +3.02, vx(-) = -3.09, ratio 1.02.
  Tracker-free occupancy centroid: +3.17 / -3.41.
  Corrected reading: drift is symmetric, magnitude
  ~3.0 sites/time at Delta = 2 (assignment-dependent at
  the ~10% level).
- Root cause: greedy sequential matching in dense
  birth/death conditions; identity inheritance biases
  same-sign links in the detection-order direction. The
  ensemble x-reflection symmetry requires |vx(+)| =
  |vx(-)|; the greedy tracker breaks it (x-reflected
  fields give +1.82 / -4.39 instead of swapped
  magnitudes).
- What stands: drift direction and exact reversal with
  shear sign (C5/C6 direction claims); no trial reverses
  direction under any tracker.
- Affected: v0.1.0 drift magnitude readings; any future
  drift claim must use global assignment or a
  symmetry-checked tracker. (v0.2.0 eta=0 drift +-0.75
  was symmetric under the greedy tracker in the sparse,
  long-lived regime; re-checking it under global
  assignment is an open item.)

### R3 — Lifetime censoring (C9): STANDS, no correction

- Before: completed-track mean lifetimes, ratio
  Delta=0.5 / Delta=2 = 2.807.
- After: fully-observed tracks only (birth-to-death):
  ratio 2.807, identical. Censoring negligible
  (Delta=0.5: 98.0% fully observed; Delta=2: ~100%),
  partly window phase.
- Root cause of concern: tracks present at window start
  / surviving at window end are dropped from completed
  means; here the fractions are too small to move C9.

### R4 — Trial-level dominance (Q4): no correction

- Leave-one-out means keep every headline direction and
  ordering; per-trial values now in
  `results_v0.1.1_validation.json`. No single trial
  dominates any v0.1.0 claim.

### R5 — Numerical convergence (Q5): WEAKENS (small)

- Before: vort(Delta=2, dt=0.05) = 6.255.
- After: dt-halved 6.048 +- 0.062 SE (-3.3%, > 2 SE);
  global drift stable (+3.02 -> +3.05, -3.09 -> -3.21).
  Greedy asymmetry is recording-interval dependent
  (+0.60/-5.74 at 0.1, +2.30/-3.21 at 0.5); global
  comparatively stable.
- Root cause: Euler-Maruyama bias at dt=0.05 and/or
  Brownian path variation; 8 trials cannot fully separate
  them. Counts carry a few-percent dt uncertainty;
  directions and orderings do not.
