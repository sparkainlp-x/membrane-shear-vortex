<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.1.0 — Shear-vortex membrane (IMAP filament analogue)

**Score: 14/14 claims PASS** (scored seed base 301, 8 trials/point,
8/8 tests). Robustness seed base 401 also 14/14. Deterministic
re-run reproduces results_v0.1.0.json byte-for-byte.

One scoring correction, documented: C14 initially scored FAIL
(band fraction 0.535) because the code averaged per-frame ratios,
counting zero-vortex frames as 0. The prereg claim is "fraction
of vortices in the interface band" — a ratio of totals. The
implementation was aligned to the frozen text and the run
repeated deterministically; measured band fraction is 1.000
(every vortex sits on the interface plaquette row). No bar moved.

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"vortex", "heliosphere" are analogies for frequency shear and
phase winding at an interface. No claims about real
heliophysics, plasma, or NASA data. This shows the shear-vortex
mechanism exists in the toy, not that IMAP saw one.

## Findings

**Shear threshold (C1, C2, C7 PASS).** Vortex count per frame:
0.00 at Delta=0 and 0.1, 1.34 at 0.2, 2.68 at 0.3, 3.37 at 0.5,
5.08 at 1, 6.25 at 2, 6.65 at 3. Onset is sharp, between
Delta=0.1 and 0.2, then growth saturates. Zero shear: exactly
no vortices.

**Scalloping (C3, C4 PASS).** Interface roughness rises
0.319 -> 1.095 (Delta 0 -> 2), coherence R_int falls
0.950 -> 0.756; across the sweep, roughness tracks vortex count
with correlation 0.99. The boundary deforms exactly when and as
much as vortices appear — scalloping is the vortices' footprint,
not a precursor (within this design's resolution).

**Drift — the IMAP test (C5, C6 PASS).** At Delta=+2, positive
vortices drift +1.78 sites/time, negative vortices -4.38.
Reversing the shear reverses both: at Delta=-2, vx(+) = -4.46,
vx(-) = +1.73. Drift direction is set by shear sign x vortex
sign, as a vortex at a sheared boundary should behave in the
toy. Magnitudes are asymmetric between signs (the fast-side
sign moves ~2.5x faster); the design does not separate tracking
bias from dynamics there — stated plainly.

**Persistence (C9 PASS).** Mean vortex lifetime 1.61 time units
at Delta=0.5 (near threshold) vs 0.57 at Delta=2: near onset,
filaments are fewer but longer-lived; strong shear makes many
short-lived ones. Median lifetimes 0.94 vs 0.50.

**Noise is the seed, not the destroyer (C8, C11 PASS).** At
eta=0, Delta=2: exactly 0 vortices — pure shear phase-locks
into an x-uniform twisted state; the overdamped toy has no
Kelvin-Helmholtz instability of its own. Vortex count grows
with noise: 3.04 / 6.20 / 12.48 at eta = 0.3 / 0.6 / 1.0.
Contrast membrane-collision, where heat melts order: here heat
creates the structure, shear organizes it.

**Coupling suppresses (C10 PASS).** At Delta=1, vortex count
14.93 / 7.71 / 5.17 / 3.29 / 2.56 at K = 0.3 / 0.6 / 1 / 1.5 / 2.
Stronger coupling smooths the boundary against winding.

**Hysteresis (C12 PASS).** In the shear cycle, the Delta~0.5
bin holds 0.17 vortices/frame on the up-leg but 6.75 on the
down-leg: once the active phase has wound the boundary, the
filament population persists well into the quieting phase.
(At Delta~1 the legs cross, 6.36 up vs 4.81 down — nucleation
lag on the way up, persistence on the way down; the claim was
frozen only for the 0.5 bin.)

**Decoupling (C13 PASS).** Cutting coupling across the
interface entirely (k_int=0) leaves vortex count unchanged
(6.09 vs 6.29): interface winding is kinematic — two streams
winding past each other — not coupling-mediated nucleation.

**Localization (C14 PASS).** Band fraction 1.000: every vortex
in every scored trial sits on the interface plaquette row. The
filament analogue lives exactly at the boundary, nowhere else.

## Reading

In the toy, the IMAP story's mechanism is real but conditional:
shear alone does nothing localized; shear + noise nucleates
vortex pairs at a sharp threshold, the boundary scallops in
lockstep, vortices drift with direction set by shear sign, and
the population remembers the active phase on the way down. If
the analogy carries anything, it is that a drifting filament is
the right confirmation test — in the toy, drift reversal under
shear reversal is exact.

## Sharpest next follow-on

Inertial (swing-equation) variant: does inertia give the toy a
true Kelvin-Helmholtz instability — vortex nucleation at
eta=0 above a shear threshold — removing the noise-seed
requirement? Then stream-width ratio and drift-speed scaling
law vs Delta.
