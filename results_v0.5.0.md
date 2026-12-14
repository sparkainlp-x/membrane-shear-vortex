<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.5.0 — Band-existence map

**Score: 11/12 claims PASS** (scored seed base 1101).
F6 FAILS honestly (below). Robustness seed base 1201: also
11/12, same FAIL (deterministic arms identical; jitter
vort 7.51 vs 1.44, scored 7.06 vs 1.42). Local only — not
pushed. Same-seed re-run reproduces results_v0.5.0.json
byte-for-byte (deterministic growth arms cached exact
scanner outputs in /tmp during the run; stochastic arm
seeded).

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"heliosphere", "Kelvin-Helmholtz" are analogies for frequency
shear and phase winding at an interface. No claims about real
heliophysics or plasma. Existence is a protocol reading
(amp=0.01 prepared mode, T=80, dt=0.05, ampmax>=1 within
|u-u_k|<=0.25 of the frozen v0.4.0 centres, u step 0.1,
Delta<=2.8), not a critical exponent; tongues narrower than
the grid or above the Delta cap are missed by construction.

## Existence map (Arms A+B, F2-F5, F12 PASS; replication)

Existence patterns k=0..9 (centres u=[1.112, 1.501, 2.416,
2.907, 3.544, 4.472, 5.850, 6.708, 8.050, 8.431]):

    m=6  mode4 1110001000 (4)   mode8 1111001100 (6)
    m=7  mode4 1111111100 (8)   mode8 1111111100 (8)
    m=8  mode4 1100000100 (3)   mode8 1100000100 (3)
    m=9  mode4 1110100110 (6)   mode8 1110100110 (6)
    m=12 mode4 1111001010 (6)   mode8 1111001010 (6)

Existence count is strongly non-monotone in m (F2): m=7 is
rich (8/10, bands to Delta=2.46 — the coarse v0.4.0 grid,
Delta<=1.9 step 0.05, missed most of them and read m=7 as
1100000000), m=8 is sparse (3/10), m=12 recovers to 6/10.
Odd m in {7,9} average 7.0 vs even {6,8,12} 4.33 (F3,
descriptive split, not a parity law — m=12 even is rich,
m=6 even is not). Mode 8 existence equals mode 4 in 48/50
cells (F4): the skeleton is shared across modes, as v0.4.0
found for positions. k=0 exists in every row; k>=8 only at
m>=9 (F5). Ampmax is bimodal (grow points >=1.03, stable
<=0.08 in Arms A+B): existence is not a threshold artifact.
But centres are not sufficient (F12): 27 extra-band grow
points across mode-4 rows lie outside every centre window
(e.g. m=6 grow u=4.0, 5.1, 6.1; m=8 grow u=5.2, 5.3, 7.4) —
the tongue set is denser than the 10-centre series.
Window sensitivity: half-window 0.18/0.35 changes at most
2 cells per row (JSON), no count ordering flips.

## What governs existence (Arms C-E, F6 FAIL, F7/F8 PASS)

Damping (Arm C, m=8 mode 4, counts k<=7): gamma
0.5/0.75/1.0/1.25/1.5 -> 3/6/3/5/7. **F6 FAILS**: the
v0.3.0 gamma-window reading (peak 0.75, close by 1.5) does
not govern band existence — gamma=1.5 is the richest row
(0111111100, only k=0 lost), and gamma=1.0 is a local
minimum, tied sparsest. Bar not moved. Reading: at m=8,
gamma=1 sits in a tongue gap; moving gamma either way
fills bands. Existence is tongue intersection in
(m, gamma) space, not a damping window. (v0.3.0's window
was jitter vortex count at island centres, a different
readout; both can hold.)

Strip width (Arm D, m=8 mode 4): ly=16: 1100000000 (2),
first grow u=1.1; ly=24: 1100000100 (3), first grow u=0.9;
ly=32: 1111001100 (6), first grow u=0.7. F7 passes: onset
slides down in u as the strip widens (locked threshold
K/4 -> K/6 -> K/8) and the pattern itself changes (ly=32
differs in 3 cells). Width governs both onset and which
high bands exist — wider stream, richer existence at
fixed m.

Modes (Arm E): m=8 modes 3/6/12 existence 1100000000 /
1100000000 / 1110000000, m=12 mode 3: 1100001010; agreement
with same-m mode 4 is 9/9/8/8 cells (F8). No
commensurability effect at this resolution: modes 3, 6, 12
see the same skeleton as 4 and 8, with count differences
only at the sparse m=8 row.

## Held-out m (Arm F, F9/F10 PASS at/above bar)

Frozen neighbour-majority predictions vs observed:
m=11 mode 4: pred 1110101100, obs 1110100011 — 6/10, at
the bar (misses are all high-k: predicted k6/k7 present,
observed k8/k9 present instead; grow u to 8.2).
m=14 mode 4: pred 1111101000, obs 1111101101 — 8/10
(misses k7, k9).
m=11 mode 8: obs 1110100011, identical to mode 4 (6/10 vs
the shared prediction). Low-k existence (k<=5) is predicted
perfectly at both held-out m (12/12 cells); high-k
existence is where neighbour majority fails — tongues move
with m faster than the centre spacing at high u.

## Guards (Arms G/H, F1/F11 PASS)

dt=0.025 vs 0.05 membership agrees 6/6, ampmax identical
to 0.001 (incl. m=7 high band Delta=2.46, ampmax 3.706).
Jitter vort at m=8: Delta=0.5 (existent band) 7.06 vs
Delta=1.0 (absent-centre region) 1.42, 8 trials seed 1101
(robustness 7.51 vs 1.44) — deterministic existence tracks
the jitter island readout.

## Reading

Band existence is not governed by m through u-scaling
alone, nor by parity, band index, or mode: it is tongue
intersection in (m, gamma, ly) space at fixed mode skeleton.
Positions follow the sqrt(u_k) series where tongues exist
(v0.4.0); whether a tongue exists at a given (m, k) is
sensitive to every parameter that moves the resonance —
damping (count 3->7 over gamma at m=8, F6 window reading
falsified), strip width (2->6 over ly=16->32, onset u
1.1->0.7), and m itself non-monotonically (8/10 at m=7,
3/10 at m=8). Low-k existence is robust and predictable
out of sample; high-k existence is not neighbour-predictable
(held-out misses concentrated at k>=6). Extra-band tongues
outside the centre series are common (27 points), so the
series is a skeleton, not the full tongue set.

## Sharpest next follow-on

Tongue geometry: fine (m, Delta) existence contours at
fixed k (continuous m sweep 6..14) to see tongue width/
slope in m and why m=8/gamma=1 is a gap; Floquet/linear
stability of the slipping base state vs nonlinear ampmax
existence (fast existence predictor, tests whether tongues
are linear-instability tongues); gamma x m existence map
at mode 4 to locate the F6 dip structure.
