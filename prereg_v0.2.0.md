<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.2.0 — Inertial shear-vortex membrane

Date: 2026-12-12. Frozen BEFORE the scored run. Jean's brief:
"Build the inertial variant next", following v0.1.0's sharpest
follow-on.

v0.1.0 (overdamped) measured: noise seeds vortex nucleation;
at eta=0, Delta=2, exactly 0 vortices — pure shear phase-locks
/ slips uniformly, no Kelvin-Helmholtz instability. Question:
does inertia give the toy a true KH-style instability —
vortices nucleating at eta=0, seeded by perturbation growth
rather than noise?

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"heliosphere", "Kelvin-Helmholtz" are analogies for frequency
shear and phase winding at an interface. No claims about real
heliophysics or plasma. This tests the mechanism in the toy,
not what IMAP saw.

## Model

Same strip as v0.1.0 (LX=96 periodic x, LY=24 open y, interface
between rows LY/2-1 and LY/2, omega = -Delta/2 bottom,
+Delta/2 top, K=1), second-order dynamics:

  m * theta'' + gamma * theta' = omega(y)
      + K * sum_{4 neighbours} sin(theta_j - theta_i) + eta*noise

Baseline gamma=1 (so m->0 recovers v0.1.0 exactly), eta=0
unless an arm says otherwise. Initial phases Gaussian jitter
sigma0=0.1 about 0, initial velocity 0 (jitter-IC arms).

Integrator: classical RK4 on (theta, v), dt=0.05; noise as
Euler-Maruyama kick v += (eta/m)*sqrt(dt)*N(0,1) per step, so
the m->0, gamma=1 SDE limit matches v0.1.0. Numerical failure
mode: a dt artifact masquerading as instability. Guards, all
frozen as claims: zero-perturbation control (C8, must stay
exactly x-uniform), m->0 controls (C9, C10), dt-halving arm
(C16). Trials are batched for vectorization only; dynamics
identical per trial.

Analytic anchor: an x-uniform locked state exists only for
Delta <= K/6 = 0.167 (interface bond must carry cumulative
torque 6*Delta; sin(interface jump) = 6*Delta/K). Above that
the x-uniform base state slips uniformly. The instability
question is whether x-modulations of the slipping state grow
(localizing slips into vortices) or decay.

Perturbation protocol (Arm B, deterministic, eta=0): start at
the x-uniform base state (1D row dynamics integrated with the
same m, gamma for T_prep=200; locked or uniformly slipping)
plus a deterministic interface perturbation
pert[y,x] = amp * s(y) * exp(-d(y)/2) * cos(2*pi*mode*x/LX),
s=+1/2 above interface, -1/2 below, d = row distance from
interface. Baseline amp=0.01, mode=4. Readouts: jump-mode
amplitude a(t) (Fourier amplitude of interface-jump modulation
at that mode), ampmax over T=80, envelope growth rate
(rolling-max envelope, log-linear fit where envelope in
[0.03, 0.5]), t_nuc = first frame with vortex count > 0,
vortmax. Zero-perturbation control is amp=0.

Readouts otherwise as v0.1.0: vortex = plaquette winding,
count = mean total |winding| per frame; roughness / R_int;
drift by greedy tracking.

Pilot (seeds 99 / 99000, grid-ranging only, never used to move
a bar) found the regime: eta=0 nucleation at large m and
moderate Delta (m=10, Delta=0.5: ~7.3 vortices/frame; m=5,
Delta=0.5: ~2.1; Delta>=2: ~0 at all m<=10; m<=1, Delta=0.5:
~0); perturbation amp=0.01 grows to ~3.9 and nucleates at
(m>=1, Delta=0.5), stays ~0.01 at (5, 0.1), (5, 2), (0.2, 0.5);
amp=0.001 still nucleates at (5, 0.5); drift at (5, +-0.5),
eta=0 is +-0.72 sites/time by sign, reversing with shear;
gamma=2 kills nucleation at (5, 0.5), gamma=0.5 amplifies it;
eta still promotes count at (5, 0.5) (2.1 -> 22.9 at eta=1).
Pilot values cited only to show bars are testable; every bar
is a round threshold; scored run uses fresh seeds.

## Design

8 trials per stochastic point. Scored seed base 501 (FRESH);
robustness re-run seed base 601, kept out of the package,
values cited in the write-up only. Stochastic arms: T=120,
record t=40..120 every 0.5 unless stated. Power: pilot
trial-to-trial spread at nucleating points is O(1) vortex;
bars below have margins of several SE except deliberately
risky C5/C10.

### Arms
A. (m, Delta) map at eta=0: m in {0.2, 1, 2, 5, 10},
   Delta in {0.25, 0.5, 0.75, 1, 1.5, 2}. (Threshold curve
   or its absence; shear window; scalloping correlation at
   m=5; persistence windows 40-80 vs 80-120 from same frames.)
B. Growth protocol (deterministic): (m, Delta) in
   {(0.2,0.5), (1,0.5), (5,0.5), (10,0.5), (5,0.1), (5,1),
   (5,2), (1,2)} mode=4 amp=0.01; mode scan at (5,0.5),
   mode in {1,2,4,8,16}; amp scan at (5,0.5) mode=4,
   amp in {0.001, 0.1}; zero-perturbation (10,0.5) amp=0.
   T=80, record every 0.25 from t=0.
C. Controls: m=0 first-order (v0.1.0 code path) Delta in
   {0.5, 2}, eta=0; m=0.05, Delta=0.5, eta=0; m=0.05,
   Delta=2, eta=0.6 (integrator validation vs v0.1.0's 6.25).
D. Drift at eta=0: m=5, Delta in {+0.5, -0.5}, T=200,
   record t=80..200 every 0.25, tracking.
E. Noise interplay: (m=5, Delta=0.5) and (m=1, Delta=2),
   eta in {0.3, 0.6, 1.0} (eta=0 points from Arm A).
   (Does inertia replace noise as the seed, flatten/invert
   the v0.1.0 noise curve, or add a parallel channel?)
F. Damping: m=5, Delta=0.5, eta=0, gamma in {0.2, 0.5, 2, 4}
   (gamma=1 from Arm A). (Overdamped recovery?)
G. dt-halving: (m=10, Delta=0.5, eta=0) counts at dt=0.025
   (dt=0.05 from Arm A); growth (5,0.5) at dt=0.025.

Each arm discriminates: A maps where in (m, Delta) nucleation
lives; B separates true linear instability (small-amp growth
from base state) from transient/jitter nucleation; C guards
integrator and overdamped limit; D tests whether eta=0
vortices behave like v0.1.0's (drift reversal); E separates
noise-as-seed vs noise-as-amplifier once inertia exists;
F separates inertia from mere underdamping ratio m/gamma;
G guards dt artifacts.

## Frozen claims

- C1 (eta=0 nucleation exists): vort_A(m=5, Delta=0.5) >= 1.0.
  Pilot: 2.11.
- C2 (inertia threshold): vort_A(m=0.2, Delta=0.5) <= 0.5 AND
  vort_A(m=10, Delta=0.5) >= 3.0. Pilot: 0.00 / 7.30.
- C3 (shear window, not monotone): vort_A(m=5, Delta=2) <= 0.5
  AND vort_A(m=5, Delta=0.75) >= vort_A(m=5, Delta=2) + 2.
  Pilot: 0.00 / 9.65.
- C4 (perturbation amplification): ampmax_B(5, 0.5, mode4,
  amp=0.01) >= 1.0 (100x) within T=80. Pilot: 3.93.
- C5 (positive growth rate; risky): envelope growth rate at
  (5, 0.5) >= 0.005 /time. Pilot: 0.018.
- C6 (no growth at stable points): ampmax_B(5, 2) <= 0.05 AND
  ampmax_B(0.2, 0.5) <= 0.05 AND ampmax_B(5, 0.1) <= 0.05.
  Pilot: 0.010 / 0.013 / 0.010.
- C7 (small-amp nucleation): amp=0.001 at (5, 0.5) reaches
  ampmax >= 1.0 within T=80. Pilot: 3.69, t_nuc=56.
- C8 (zero-perturbation control): amp=0 at (10, 0.5):
  ampmax <= 1e-9 AND vortmax = 0. Pilot: exactly 0.
- C9 (m->0 control): vort_C(m=0, Delta=0.5, eta=0) <= 0.5 AND
  vort_C(m=0.05, Delta=0.5, eta=0) <= 0.5. Pilot m=0.05: 0.00.
- C10 (integrator validation; risky): 3 <= vort_C(m=0.05,
  Delta=2, eta=0.6) <= 10. v0.1.0 m=0 value: 6.25.
- C11 (drift at eta=0): Arm D Delta=+0.5: vx(+) >= +0.4 AND
  vx(-) <= -0.4 sites/time. Pilot: +0.72 / -0.72.
- C12 (drift reversal): Arm D Delta=-0.5: vx(+) <= -0.4 AND
  vx(-) >= +0.4. Pilot: -0.74 / +0.71.
- C13 (scalloping tracks): Pearson correlation across Arm A
  m=5 Delta sweep between mean vort and mean roughness >= 0.8.
- C14 (noise amplifies, not required): vort_E(5, 0.5, eta=1)
  >= vort_A(5, 0.5, eta=0) + 2 AND vort_A(5, 0.5) >= 1.0.
  Pilot: 22.85 vs 2.11.
- C15 (damping kills): vort_F(gamma=2) <= 0.5 AND
  vort_F(gamma=0.5) >= 2.0 at (5, 0.5). Pilot: 0.00 / 14.91.
- C16 (dt stability): |vort_G(dt=0.05) - vort_G(dt=0.025)| <=
  0.3 * vort_G(dt=0.025) at (10, 0.5). Pilot: identical means.
- C17 (not a transient): Arm A window mean vort t=80..120 >=
  window t=40..80 at (5, 0.5). Pilot single trial: 4.25 vs 0.65.
