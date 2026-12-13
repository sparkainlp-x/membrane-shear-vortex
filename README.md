<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# membrane-shear-vortex

Classical toy simulation testing the NASA IMAP filament idea in
a Kuramoto membrane: two streams (fast/slow natural frequency)
meet at an interface; shear = frequency difference. Does the
boundary nucleate vortices, scallop, and drift — IMAP's actual
confirmation test?

**v0.1.0: 14/14 preregistered claims PASS** (seed 301; robustness
seed 401 also 14/14; 8/8 tests). Headlines: sharp shear
threshold (onset Delta 0.1-0.2); scalloping tracks vortex count
at r=0.99; vortex drift reverses exactly when shear reverses;
noise seeds nucleation (eta=0 gives zero vortices — no
Kelvin-Helmholtz instability in the overdamped toy); shear-cycle
hysteresis (0.17 up-leg vs 6.75 down-leg vortices at Delta~0.5).

**v0.1.1 validation (external review, tested on the real code):**
two v0.1.0 readings corrected. (1) The r=0.99 scalloping
correlation was inflated by a branch-cut flaw in the roughness
metric (std of wrapped angles); corrected circular metrics
correlate at 0.83/0.80 and saturate after Delta~1 — interface
phase dispersion rises at onset, then saturates; no geometric
contour was measured. (2) The reported 2.5x sign-speed drift
asymmetry was a greedy-tracker processing-order artifact
(reversing the order flips the fast sign); global assignment
gives symmetric drift +-3.0 sites/time. Direction and
shear-reversal stand; lifetime ratio 2.807 stands under
censoring analysis; no single trial dominates any claim.
See `results_v0.1.1_validation.md`.

**v0.2.0: 17/17 preregistered claims PASS** (seed 501; robustness
seed 601 also 17/17; 16/16 tests). Inertial (swing-equation)
variant: m*theta'' + gamma*theta' = omega + K*sum sin + eta*noise.
Headlines: inertia gives a true noise-free instability, but only
inside an island — large m (>=5), moderate shear (Delta ~0.5-1.0,
peak shifting down as m rises), intermediate damping (gamma=2
kills it, gamma=0.2 suppresses it); at Delta>=1.5 nothing
nucleates at any m<=10. A deterministic amp=0.001 interface
perturbation grows ~400x and nucleates vortex pairs (modes 1-8;
mode 16 stable); zero-perturbation control stays exactly uniform.
Eta=0 vortices drift +-0.75 sites/time by sign, reversing with
shear, lifetimes ~7; scalloping tracks count at r=0.96. Noise
still amplifies (2.09 -> 21.07 at eta=1) but is no longer
required inside the island; outside it, noise remains the only
seed. Controls: m->0 recovers v0.1.0 (6.12 vs 6.25 at eta=0.6);
dt-halving changes count by 0.3%.

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"vortex", "heliosphere" are analogies for frequency shear and
phase winding at an interface. No claims about real
heliophysics, plasma, or NASA data.

## Files

- `prereg_v0.1.0.md` — frozen claims, design, pilot note
- `shear.py` — model, winding readout, vortex tracking
- `run_v010.py` — scored run (`run_v010.py [seed] [out.json]`)
- `test_shear.py` — 8 tests
- `results_v0.1.0.md` / `results_v0.1.0.json` — measured results
- `prereg_v0.2.0.md` — inertial variant, frozen claims
- `shear2.py` — swing-equation integrator, base state, growth protocol
- `run_v020.py` — scored run (`run_v020.py [seed] [out.json]`)
- `test_shear2.py` — 8 tests
- `results_v0.2.0.md` / `results_v0.2.0.json` — measured results

Run: `~/workspace/.py311/bin/python3.11 run_v010.py` (v0.1.0),
`~/workspace/.py311/bin/python3.11 run_v020.py` (v0.2.0)
Tests: `~/workspace/.py311/bin/python3.11 -m pytest test_shear.py test_shear2.py -q`

AGPL-3.0. Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP).
