<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.1.0 — Shear-vortex membrane (IMAP filament analogue)

Date: 2026-12-11. Frozen BEFORE the scored run. Jean's brief:
"Test with our simulation. Do all logic for maximum scientific
outcomes", after NASA's IMAP probe found a wispy "filament" at the
heliosphere boundary, consistent with a decade-old simulation
prediction that fast/slow solar-wind stream interaction spins up
giant vortices that scallop the boundary; IMAP's confirmation test
is whether the filament drifts the way a vortex should.

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"vortex", "heliosphere", "stream" are analogies for frequency
shear and phase winding at an interface. No claims about real
heliophysics, plasma, or NASA data. This tests whether the
shear-vortex mechanism exists in the toy, not whether IMAP saw
one. Order parameters are geometric overlaps, not consciousness.

## Model

Strip of Kuramoto phase oscillators, LX=96 (periodic along the
interface, x) by LY=24 rows (open in y: missing neighbours
omitted). Periodic x is required so vortices can drift along the
boundary without hitting a wall; open y avoids a second,
opposite-shear interface that periodic y would create.

  d(theta_i)/dt = omega(y) + K * sum_{4 neighbours} sin(theta_j-theta_i)
                  + eta * noise

- omega = -Delta/2 for bottom half (slow stream), +Delta/2 for
  top half (fast stream). Shear = Delta. Interface between rows
  LY/2-1 and LY/2.
- Baseline K=1.0, eta=0.6 (ongoing phase noise, "heat"), dt=0.05.
  Initial phases: Gaussian jitter sigma=0.1 about 0.
- Run T=120, discard t<40 transient, record every 0.5 (drift /
  lifetime arms record every 0.25, T=160, discard t<40).

Readouts:
- Vortex = plaquette phase winding: sum of wrapped phase
  differences around a unit square / 2pi = +/-1. Count = mean
  total |winding| per recorded frame. Interface band = plaquette
  rows LY/2-3 .. LY/2+1.
- Scalloping: interface roughness = std over x of wrapped phase
  jump across the interface; interface coherence R_int =
  |mean_x exp(i * jump)|.
- Drift: greedy frame-to-frame vortex tracking (same sign,
  nearest within 4 sites), mean vx by vortex sign, sites/time.
- Persistence: tracked vortex lifetime (time from appearance to
  disappearance), mean over completed tracks.

Pilot (seed 99, grid-ranging only, never used to move a bar)
established the regime: pure shear at eta=0 phase-locks into an
x-uniform twisted state (no localized vortices — overdamped
Kuramoto has no Kelvin-Helmholtz instability); ongoing noise
seeds localized phase slips at the interface, which appear as
vortex-antivortex pairs. Pilot values cited only to show bars
are testable; every bar is a round threshold; scored run uses
fresh seeds.

## Design

8 independent trials per point (independent RNG streams from the
scored seed). Scored seed base 301 (FRESH); robustness re-run
seed base 401, kept out of the package, values cited in the
write-up only. Power: trial-to-trial SD of time-averaged vortex
count in pilot ~<1, so SE of an 8-trial mean <0.4; bars below
have margins of several SE except deliberately risky C8/C13.

### Arms
A. Shear sweep Delta in {0, 0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.5, 2, 3}
   at baseline. (Threshold, scalloping, localization.)
B. Drift: Delta in {+2, -2, +0.5}, fine recording, tracking.
   (IMAP confirmation analogue + persistence lifetimes.)
C. Controls: Delta=0 (in A); eta=0 at Delta=2 (no noise);
   interface coupling k_int=0 vs 1 at Delta=2 (streams decoupled
   across the interface only).
D. Coupling sweep K in {0.3, 0.6, 1, 1.5, 2} at Delta=1.
   (Does stronger coupling suppress or organize vortices?)
E. Heat sweep eta in {0, 0.3, 0.6, 1.0} at Delta=2.
   (Does the filament survive jitter, cf. collision melt band?)
F. Shear cycle (solar-cycle analogue): Delta ramps 0->2 over
   t=0..80, back 2->0 over t=80..160, record every 1.0 from
   t=5; compare vortex count in Delta bins on up vs down legs.
   (Hysteresis: does the boundary remember the active phase?)

Each extra arm discriminates a mechanism: D separates coupling
suppression from shear drive; E separates noise-as-seed from
noise-as-destroyer; F separates instantaneous response from
history dependence; C's decoupling separates kinematic winding
from coupling-mediated nucleation.

## Frozen claims

- C1 (threshold): vort(0.1) <= 0.5 AND vort(0.5) >= 2.0.
  Pilot: 0.00 and 3.49. Onset between Delta=0.1 and 0.5.
- C2 (growth): vort(2) >= vort(0.5) + 1.0. Pilot: ~6.2 vs 3.49.
- C3 (scalloping): rough(2) >= 2*rough(0) AND
  R_int(2) <= R_int(0) - 0.15. Pilot rough 1.18 vs 0.33,
  R_int 0.71 vs 0.95.
- C4 (scalloping tracks vortices): Pearson correlation across
  Arm A between mean vort and mean rough >= 0.8.
- C5 (drift, IMAP test): at Delta=+2, vx(+) >= +0.8 sites/t
  AND vx(-) <= -0.8. Pilot: +1.90 / -4.37.
- C6 (drift reversal): at Delta=-2, vx(+) <= -0.8 AND
  vx(-) >= +0.8. Pilot: -4.53 / +1.76.
- C7 (zero-shear control): vort(0) <= 0.5. Pilot: 0.00.
- C8 (noise seeds nucleation; risky): eta=0, Delta=2:
  vort <= 0.5. Shear alone does not nucleate localized
  vortices in the overdamped toy.
- C9 (persistence): mean vortex lifetime at Delta=0.5
  >= 1.5x lifetime at Delta=2. Pilot: 1.45 vs 0.59.
- C10 (coupling suppresses): vort(K=0.3) >= 2*vort(K=2) at
  Delta=1. Pilot: 14.21 vs 2.47.
- C11 (heat promotes, not destroys): vort(eta=1.0) >=
  vort(eta=0.3) + 2 at Delta=2. Pilot: ~12 vs ~3.2.
- C12 (hysteresis): down-leg vort in Delta bin [0.4,0.6]
  >= up-leg vort in same bin + 2. Pilot: 6.00 vs 1.11.
- C13 (decoupling; risky): |vort(k_int=0) - vort(k_int=1)|
  <= 0.25*vort(k_int=1) at Delta=2. Pilot: 6.22 vs 6.19.
  Winding at the interface is kinematic, not coupling-mediated.
- C14 (filament localization): fraction of vortices in the
  interface band at Delta=2 >= 0.8. Pilot: ~1.0.
