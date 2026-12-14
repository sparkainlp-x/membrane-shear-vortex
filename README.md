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

**v0.3.0: 13/14 preregistered claims PASS** (seed 701;
robustness seed 801 also 14/14; 35/35 tests). Island
boundary map + resonance test. The whole island slides to
lower shear as inertia rises: Delta_peak 0.94 (m=3) ->
0.44 (m=20), both edges falling, width ~0.6-0.7. Peak
scales as Delta_peak ~ 1.7*sqrt(K/m), fitted on m<=7 and
predicting held-out m=10/15/20 within 0.065 (c/m and
constant alternatives 4-5x worse held-out; 0/200 label
shuffles fit as well). Mechanism: deterministic single-mode
growth is narrow-band in Delta (mode 4 at m=5 grows at
only 3 of 26 shear values) and the unstable mode band
migrates to shorter wavelengths as shear rises — the
jitter-IC island is the envelope of narrow (Delta, mode)
resonance bands. D1 FAILS honestly: high-shear tail at
m=10, Delta=1.8 is 0.503 vs the 0.5 restabilization bar
(robustness 0.472) — main island restabilizes, large-m
tail persists. Gamma window peaks at gamma=0.75, closes
by 1.5. External-review corrections logged paired
before/after in `CHANGELOG_REVIEW.md`.

**v0.4.0: 11/13 preregistered claims PASS** (seed 901;
robustness seed 1001 also 11/13, same FAILs). Fine
(Delta, mode) band map at m=5/10/20, modes 2/4/8/16,
Delta 0.20-1.90. Band skeleton in u=Delta*sqrt(m): onset
edge u~0.95 shared across modes, pooled mode-4 centres
cluster at u=[1.11,1.50,2.42,2.91,3.54,4.47,5.85,6.71,
8.05,8.43] with sqrt(u_k) linear in band index
(R^2=0.993); high bands shared across modes at fixed m
(m=10 centre Delta=1.075 modes 4/8/16). Held-out m=7/15:
prediction hit rate 0.50, recall 0.67 — positions predicted
where bands exist, but E4 FAILS (m=7 onset u=0.70, extra
low band; high-u bands absent at m=7). Tail: m=10
Delta~1.85 band is low/mid-mode (modes 16/24/32/40 stable
at 1.8), jitter vort(10,1.8)=0.559 fresh seed; E8 FAILS on
its grid-point reading (band centre 1.85, ampmax<1 at
exactly 1.80); genuine high-mode bands at m=20 (modes
32/40 grow at Delta=1.8). Drift with global tracker:
symmetric at all points (asymmetry <=3%), non-monotone in
Delta — slowest at the dense island centre (0.64 at
(5,0.75)), fast at sparse edges (1.57-1.67). dt=0.1 creates
spurious growth bands (pilot); dt=0.05 vs 0.025 membership
12/12.

**v0.5.0: 11/12 preregistered claims PASS** (seed 1101;
robustness seed 1201 also 11/12). Band-existence map:
mode-4/8 existence at the 10 frozen v0.4.0 centres
(|u-u_k|<=0.25, u step 0.1, Delta<=2.8) for m=6,7,8,9,12.
Existence count is strongly non-monotone in m (m=7: 8/10,
bands to Delta=2.46 — v0.4.0's coarse grid read m=7 as
2/10; m=8: 3/10; m=12: 6/10); mode 8 equals mode 4 in
48/50 cells; 27 extra-band grow points lie outside every
centre window. What governs existence is tongue
intersection in (m, gamma, ly) space, not parity, band
index, or mode: at m=8, gamma counts (k<=7) are
3/6/3/5/7 for gamma=0.5/0.75/1.0/1.25/1.5 — F6 FAILS,
the v0.3.0 damping-window reading does not govern
existence, gamma=1 is a tongue gap; strip width ly=16/24/32
gives counts 2/3/6 with onset u 1.1/0.9/0.7; modes 3/6/12
agree with mode 4 in 8-9/10 cells. Held-out neighbour-
majority predictions: m=11 6/10 (at bar, high-k misses),
m=14 8/10; low-k (k<=5) predicted 12/12. dt guard 6/6;
jitter vort tracks existence (7.06 existent vs 1.42
absent at m=8).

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
- `prereg_v0.3.0.md` — island map + resonance, frozen claims
- `shear3.py` — batched grid runner, growth scan, boundary helpers
- `run_v030.py` — scored run (`run_v030.py [seed] [out.json]`)
- `test_shear3.py` — 9 tests
- `results_v0.3.0.md` / `results_v0.3.0.json` — measured results
- `CHANGELOG_REVIEW.md` — external-review correction log
- `validate_v011.py` / `results_v0.1.1_validation.md` — v0.1.1 validation
- `prereg_v0.4.0.md` — band map + harmonic matching, frozen claims
- `shear4.py` — lean growth scan, slip rate, spike bands
- `run_v040.py` — scored run (`run_v040.py [seed] [out.json]`)
- `test_shear4.py` — 6 tests
- `results_v0.4.0.md` / `results_v0.4.0.json` — measured results
- `prereg_v0.5.0.md` — band-existence map, frozen claims
- `shear5.py` — ly-general growth scan, existence extraction
- `shear5_scan.c` — C twin scanner (speed; equivalence tested)
- `run_v050.py` — scored run (`run_v050.py [seed] [out.json]`)
- `test_shear5.py` — 5 tests
- `results_v0.5.0.md` / `results_v0.5.0.json` — measured results

Run: `~/workspace/.py311/bin/python3.11 run_v010.py` (v0.1.0),
`~/workspace/.py311/bin/python3.11 run_v020.py` (v0.2.0),
`~/workspace/.py311/bin/python3.11 run_v030.py` (v0.3.0),
`~/workspace/.py311/bin/python3.11 run_v040.py` (v0.4.0),
`~/workspace/.py311/bin/python3.11 run_v050.py` (v0.5.0)
Tests: `~/workspace/.py311/bin/python3.11 -m pytest test_shear.py test_shear2.py test_shear3.py test_validate_v011.py test_shear4.py test_shear5.py -q`

AGPL-3.0. Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP).
