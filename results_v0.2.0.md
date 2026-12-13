<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.2.0 — Inertial shear-vortex membrane

**Score: 17/17 claims PASS** (scored seed base 501, 8 trials/point,
16/16 tests incl. v0.1.0 suite). Robustness seed base 601 also
17/17 (map island reproduced: m=5 peak 9.78 at Delta=0.75,
m=10 peak 7.38 at Delta=0.5; corr 0.962; drift +0.75/-0.76).
Deterministic re-run reproduces
results_v0.2.0.json byte-for-byte. Public on GitHub.

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"heliosphere", "Kelvin-Helmholtz" are analogies for frequency
shear and phase winding at an interface. No claims about real
heliophysics or plasma. Inertia gives the toy a genuine
noise-free instability; that is a statement about the toy.

## Findings

**Eta=0 nucleation exists — an island in (m, Delta), not a
threshold curve (C1, C2, C3 PASS).** Vortex count per frame at
eta=0, gamma=1 (rows m, columns Delta = 0.25/0.5/0.75/1/1.5/2):

    m=0.2   0.00  0.00  0.01  0.00  0.01  0.03
    m=1     0.00  0.01  0.00  0.00  0.02  0.00
    m=2     0.00  0.00  0.00  0.55  0.00  0.00
    m=5     0.01  2.09  9.61  3.84  0.03  0.00
    m=10    0.00  7.22  4.19  1.20  0.02  0.01

Nucleation needs large inertia (m>=5 for a strong effect,
m=2 marginal at Delta=1 only) AND moderate shear: a window
Delta ~0.5-1.0, peak shifting to lower Delta as m grows
(m=5 peaks at 0.75, m=10 at 0.5). At Delta>=1.5 nothing
nucleates at any m<=10; at Delta=0.25 nothing either. This is
not the naive KH picture (more shear = more unstable): too
much shear slips too fast for the modulation to localize.
Counts grow in time, not transient decay (C17: window means
0.58 -> 3.59 at m=5, Delta=0.5; 1.63 -> 12.74 at m=10).

**True perturbation growth from the base state (C4-C8 PASS).**
A deterministic amp=0.01 interface modulation (mode 4) on the
x-uniform slipping state at (m=5, Delta=0.5) amplifies to
ampmax=3.93 (~400x), envelope growth rate +0.019/time, first
vortices at t=25.5. Amp=0.001 also nucleates (ampmax 3.69,
t_nuc=56) — small-amplitude instability, not a finite-amplitude
trigger. At stable points the same perturbation stays put:
ampmax 0.010 at (5, 2), 0.013 at (0.2, 0.5), 0.010 at (5, 0.1)
(locked state). Zero-perturbation control at (10, 0.5) stays
exactly x-uniform (ampmax=0, no vortices) — the instability
is seeded by the perturbation, not by numerical noise.
Mode scan at (5, 0.5): modes 1, 2, 4, 8 all grow to ~3.8-3.9
(vortmax = 2*mode: vortex-antivortex pairs per wavelength);
mode 16 is stable (ampmax 0.010) — a short-wavelength cutoff.
One nuance stated plainly: the envelope growth-rate fit is a
crude readout where growth is fast/oscillatory (fit returns
-0.25 at m=1 and -0.006 at m=10, Delta=0.5, even though
ampmax reaches 3.68 at both); ampmax and t_nuc are the clean
discriminators. Also: at m=1, Delta=0.5 the deterministic
interface perturbation grows and nucleates, yet jitter-IC
trials at m=1 show ~0 sustained vortices — growth from a
prepared interface mode does not guarantee nucleation from
generic small jitter at marginal m.

**Controls (C9, C10, C16 PASS).** m=0 (v0.1.0 code path) and
m=0.05 at Delta=0.5, eta=0: exactly 0 vortices — overdamped
limit recovered. m=0.05, Delta=2, eta=0.6 gives 6.12
vortices/frame vs v0.1.0's 6.25 at m=0 — integrator validated
against the known result. dt-halving at (10, 0.5): 7.20
(dt=0.025) vs 7.22 (dt=0.05); growth ampmax identical to 4
decimals. No dt artifact.

**Drift and scalloping at eta=0 (C11-C13 PASS).** The
noise-free vortices behave like v0.1.0's: at m=5, Delta=+0.5,
vx(+)=+0.75, vx(-)=-0.75 sites/time; reversing shear reverses
both exactly (-0.77/+0.77). Speeds are symmetric between signs
here (v0.1.0's noisy case was asymmetric) and lifetimes are
long (~6.8-7.2 time units vs 0.57-1.61 in v0.1.0). Scalloping
tracks count across the m=5 shear window at r=0.96
(roughness 0.015 -> 1.109 -> 0.007 as Delta crosses the
window).

**Noise amplifies; it is no longer required (C14 PASS).** At
(m=5, Delta=0.5) count rises 2.09 (eta=0) -> 9.12 / 11.24 /
21.07 (eta=0.3/0.6/1.0). Inertia does not flatten or invert
the v0.1.0 noise curve; it adds a parallel noise-free channel
inside the island, while outside the island (m=1, Delta=2)
noise remains the only seed (0 -> 5.25 / 9.87 / 16.73).

**Damping window (C15 PASS).** At (m=5, Delta=0.5), eta=0:
gamma=0.2 -> 0.25, gamma=0.5 -> 15.28, gamma=1 -> 2.09,
gamma=2 -> 0.00, gamma=4 -> 0.02. Strong damping recovers
the overdamped no-nucleation result; very weak damping also
suppresses sustained count in the measurement window. The
instability lives at intermediate damping — it is not simply
the ratio m/gamma.

## Reading

Inertia changes the mechanism qualitatively: inside an island
of (large m, moderate Delta, intermediate gamma) the slipping
boundary is linearly unstable to interface modulations with a
short-wavelength cutoff, nucleating drifting vortex pairs with
no noise at all — the toy's KH-style channel. Outside the
island, v0.1.0's picture stands: noise is the seed. The shear
window (instability dies at high Delta) and damping window
are the discriminating structure; a naive "more shear, more
vortices" reading is falsified in the toy.

## Sharpest next follow-on

Map the island boundary finely in (m, Delta, gamma) and test
the resonance reading: peak Delta falls as m rises
(0.75 at m=5, 0.5 at m=10) — is the island organized by a
matching condition between slipping frequency and inertial
oscillation frequency sqrt(K/m)? Then stream-width ratio
(depinning threshold scales with half-width) and drift-speed
scaling vs Delta inside the island.
