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

Run: `~/workspace/.py311/bin/python3.11 run_v010.py`
Tests: `~/workspace/.py311/bin/python3.11 -m pytest test_shear.py -q`

AGPL-3.0. Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP).
