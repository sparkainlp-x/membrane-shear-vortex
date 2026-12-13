<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Validation v0.1.1 — membrane-shear-vortex v0.1.0 measurement review

External review adjudicated by measurement on the real code. shear.py imported read-only; no v0.1.0/v0.2.0 file modified. Seeds/parameters as v0.1.0 (scored 301, robustness 401, 8 trials/point, same offsets). Classical toy only; analogy limits as prereg_v0.1.0.

## Frozen questions and readings (stated before numbers)

- Q1 roughness: C4 stands if corr(vort,G) and corr(vort,V) both >= 0.8 (prereg bar) without saturation; weakens if one fails or corrected metrics saturate/decline after Delta~1 while vort rises; falls if neither G nor V rises Delta 0->2. C3's R_int part unchanged; roughness part judged on G/V rising 0->2 (2x bar was std-specific).
- Q2 tracker: bias explains the ~2.5x asymmetry if reversing greedy detection order flips which sign is fast, or global assignment asymmetry ratio < 1.3 where greedy > 2.
- Q3 censoring: C9 stands if fully-observed lifetime ratio Delta=0.5/Delta=2 >= 1.5; weakens 1.2-1.5; falls < 1.2.
- Q4 trial-level: dominance judged by leave-one-out means keeping headline direction/ordering.
- Q5 convergence: stands if dt-halved means within 2 SE of baseline (vort, global drift); distributions compared, dt change draws a different Brownian path.

## Q1 — Roughness branch-cut: WEAKENS

| Delta | vort | rough_std | circ_var V | grad G | R_int | frac |phi|>2.5 |
|---|---|---|---|---|---|---|
| 0 | 0.000 | 0.319 | 0.050 | 0.397 | 0.950 | 0.000 |
| 0.1 | 0.000 | 0.334 | 0.055 | 0.409 | 0.945 | 0.000 |
| 0.2 | 1.337 | 0.549 | 0.135 | 0.511 | 0.865 | 0.013 |
| 0.3 | 2.677 | 0.762 | 0.228 | 0.567 | 0.772 | 0.034 |
| 0.5 | 3.370 | 0.823 | 0.253 | 0.561 | 0.747 | 0.055 |
| 0.75 | 4.301 | 0.933 | 0.281 | 0.567 | 0.719 | 0.080 |
| 1 | 5.076 | 1.013 | 0.286 | 0.571 | 0.714 | 0.101 |
| 1.5 | 5.640 | 1.060 | 0.261 | 0.558 | 0.739 | 0.126 |
| 2 | 6.255 | 1.095 | 0.244 | 0.557 | 0.756 | 0.145 |
| 3 | 6.652 | 1.122 | 0.216 | 0.548 | 0.784 | 0.166 |

Correlations with vort across sweep (seed 301): rough_std r=0.990, circ_var r=0.830, grad_G r=0.801. Robustness (401): rough_std r=0.990, circ_var r=0.830, grad_G r=0.800.
Delta 0->2: G 0.397->0.557 (1.40x), V 0.050->0.244 (4.9x), rough_std 0.319->1.095. After Delta=1, G and V saturate/decline (G 0.571->0.548, V 0.286->0.216 at Delta=3) while vort rises 5.08->6.65; rough_std keeps rising as the near-branch-cut fraction grows to 0.166. The r=0.99 lockstep was inflated by the branch cut; corrected deformation rises at onset, then saturates. 'Scalloping' should be renamed interface phase dispersion / spatial gradient; no geometric contour is measured.

## Q2 — Tracker bias: BIAS EXPLAINS ASYMMETRY

Delta=+2 greedy (as reported): vx(+)=1.78, vx(-)=-4.38 (asymmetry ratio 2.46). Same detections, greedy right-to-left: vx(+)=4.39, vx(-)=-1.82 — the fast sign flips with processing order. Global assignment: vx(+)=3.02, vx(-)=-3.09 (ratio 1.02). X-reflected fields through shear.track: vx(+)=1.82, vx(-)=-4.39 (equivariant tracking would swap magnitudes); midline-reflection+phase-inversion reproduces the original exactly (vx(+)=1.78, vx(-)=-4.38). Ensemble x-reflection symmetry requires |vx(+)|=|vx(-)|; the greedy tracker breaks it. Drift direction and reversal (C5/C6) stand; the 2.5x magnitude asymmetry is a tracker artifact. Best current magnitude estimate is the global-assignment value, birth-cost sensitivity in JSON.

Tracker-free occupancy cross-correlation (Delta=+2): lag-1 centroid vx(+)=3.17, vx(-)=-3.41; lag-2 peak displacement +1/-1 sites in most trials, centroid vx(+)=4.48, vx(-)=-4.30 (centroid inflated by correlation wings; symmetry, not the exact value, is the point).

Synthetic tracker tests (JSON detail): clean known-speed pairs, seam crossing, nearby same-sign, creation/annihilation recovered; head-on crossing, equidistant ambiguity, and death+birth inheritance show identity errors of the kind that bias dense real data.

## Q3 — Lifetime censoring C9: STANDS

Delta=0.5: 2162 tracks; fully-observed 2118 (98.0%, mean 1.606), start-present-died 0 (0.0%), end-surviving 44 (2.0%); as-reported completed mean 1.606.
Delta=2.0: 10383 tracks; fully-observed 10381 (100.0%, mean 0.572), start-present-died 2 (0.0%), end-surviving 0 (0.0%); as-reported completed mean 0.572.
Fully-observed ratio 0.5/2 = 2.807 (as-reported ratio 2.807). Censoring is negligible partly by window phase: mean defects in first/last recorded frame are 0.00/5.50 at Delta=0.5 and 0.25/0.00 at Delta=2 (defect population bursts with the rotating interface jump; the window boundaries fall in a low-defect phase). The reviewer was right to ask; the answer does not move C9.

## Q4 — Trial-level variability

Sweep Delta=0.5 vort: mean 3.370 sd 0.116 range [3.205, 3.540] LOO means [3.345, 3.393].
Sweep Delta=2 vort: mean 6.255 sd 0.095 range [6.137, 6.360] LOO means [6.240, 6.272].
Drift Delta=2.0: greedy vx(+) 1.78±0.24, vx(-) -4.38±0.29; global vx(+) 3.02±0.16, vx(-) -3.09±0.25 (trial sd). Per-trial values in JSON; no trial reverses the drift direction.
Drift Delta=-2.0: greedy vx(+) -4.46±0.26, vx(-) 1.73±0.30; global vx(+) -3.08±0.28, vx(-) 3.05±0.28 (trial sd). Per-trial values in JSON; no trial reverses the drift direction.
Drift Delta=0.5: greedy vx(+) 1.12±0.13, vx(-) -1.67±0.10; global vx(+) 1.31±0.06, vx(-) -1.27±0.10 (trial sd). Per-trial values in JSON; no trial reverses the drift direction.

## Q5 — Convergence: WEAKENS

Delta=2 vort: dt=0.05 6.255±0.034 SE, dt=0.025 6.048±0.062 SE. Global vx(+): baseline 3.02, dt-halved 3.05; global vx(-): baseline -3.09, dt-halved -3.21. Greedy vx by recording interval (same trajectories): 0.1: +0.60/-5.74, 0.25: +1.78/-4.38, 0.5: +2.30/-3.21 (pos/neg). Global by interval: 0.1: +2.68/-2.94, 0.25: +3.02/-3.09, 0.5: +2.83/-2.81. Reading: global drift is stable under dt halving; vort count shifts a few percent with dt (Euler-Maruyama bias at dt=0.05, or path variation -- 8 trials cannot fully separate them); greedy asymmetry is recording-interval dependent, global is comparatively stable.

## Deviations and limits

- Fast replica integrator, bit-identical to shear.run at dt=0.05 (tested), used so dt can vary.
- Global tracker birth/death cost 4.5 sites; sensitivity at 2.5/10 in JSON. True drift magnitude remains assignment-dependent at the ~10% level.
- Synthetic defects: periodic-image phase fields; clean-motion accuracy does not validate dense birth/death linking, which is where bias enters.
- Validation only: no v0.1.0 number is rewritten here; corrected readings should be adopted in a future version's prereg, not retro-fitted.
