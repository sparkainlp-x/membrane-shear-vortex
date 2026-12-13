<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.4.0 — Fine (Delta, mode) band map + harmonic matching

**Score: 11/13 claims PASS** (scored seed base 901).
E4 and E8 FAIL honestly (below). Robustness seed base 1001:
also 11/13, same two FAILs (deterministic arms identical;
stochastic arms re-run: tail jitter vort(10,1.8)=0.554 vs
scored 0.559, drift symmetric at all points). Local only —
not pushed. Same-seed re-run reproduces results_v0.4.0.json
byte-for-byte (deterministic growth arms cached exact
outputs in /tmp during the run; stochastic arms seeded).

## Honest limits

Classical phase-oscillator toy. "Solar wind", "filament",
"heliosphere", "Kelvin-Helmholtz" are analogies for frequency
shear and phase winding at an interface. No claims about real
heliophysics or plasma. "Harmonic matching" is the toy's
slipping frequency vs inertial oscillation frequency
sqrt(K/m). Bands are protocol readings (amp=0.01 prepared
mode, T=80, dt=0.05, ampmax>=1, Delta grid step 0.05), not
critical exponents; band edges are grid-resolution limited.

## Band map (Arm A, E2/E3/E12/E13 PASS)

Bands (Delta intervals, ampmax>=1) by (m, mode):

    m=5  mode2  [0.41,0.59] [1.63,1.67] [1.81,1.89]
         mode4  [0.41,0.59] [1.63,1.67]
         mode8  [0.41,0.79] [1.65,1.65]
         mode16 [0.41,0.49] [0.57,1.04]
    m=10 mode2  [0.31,0.39] [0.41,0.49] [0.63,0.67] [0.72,0.79]
                [1.01,1.14] [1.16,1.24] [1.27,1.33] [1.37,1.44]
                [1.58,1.62] [1.81,1.89]
         mode4  [0.31,0.39] [0.41,0.54] [0.72,0.78] [1.01,1.14]
                [1.82,1.88]
         mode8  [0.31,0.59] [0.62,0.78] [1.01,1.14] [1.81,1.89]
         mode16 [0.31,0.83] [1.01,1.14]
    m=20 mode2  [0.21,0.49] [0.51,0.59] [0.61,0.69] [0.79,0.81]
                [0.96,1.04] [1.47,1.53] [1.76,1.84] [1.87,1.90]
         mode4  [0.21,0.49] [0.52,0.58] [0.61,0.69] [0.96,1.04]
                [1.47,1.53] [1.76,1.84] [1.87,1.90]
         mode8  [0.20,0.49] [0.61,0.69] [0.76,0.84] [1.47,1.53]
                [1.76,1.84] [1.87,1.90]
         mode16 [0.26,0.69] [0.77,0.83] [0.97,1.03] [1.07,1.13]
                [1.52,1.58] [1.76,1.84]

Band count mode 4 grows with m: 2 < 5 < 7 (E2). First-band
low edge collapses in u=Delta*sqrt(m): 0.92/0.99/0.95 at
m=5/10/20 (E3), and the low edge is shared across modes at
fixed m (0.41 at m=5, 0.31 at m=10). High bands are shared
across modes too (E12): m=10 centre Delta=1.075 for modes
4/8/16 (centres identical to 0.001), m=20 centre 1.80 for
modes 4/8. Mode structure: low modes see many narrow bands
(m=10 mode 2: 10 bands), high modes see few broad merged
bands (m=10 mode 16: [0.31,0.83] + [1.01,1.14], E13) — the
band skeleton in Delta is roughly mode-independent, mode
selects which sub-bands grow and how they merge.

## Harmonic series + held-out m (Arms A/B, E5/E6/E7 PASS, E4 FAIL)

Pooled mode-4 band centres (width_u<=0.6) cluster in u at
[1.112, 1.501, 2.416, 2.907, 3.544, 4.472, 5.850, 6.708,
8.050, 8.431]; sqrt(u_k) is linear in band index k with
R^2=0.993 (E7; slope 0.223, intercept 0.818 in the pilot
fit). Equivalently u_k ~ (0.82+0.22k)^2 — band centres
spread quadratically in index, i.e. centre Delta at fixed m
follows (a+bk)^2/sqrt(m). This is a descriptive series over
clustered centres, not a derived matching condition; the
slip-rate reading w=Omega*sqrt(m) at centres is close to u
at high Delta (Omega->Delta) and lower at the first bands.

Held-out m=7/15 (mode 4, never piloted): bands
m=7: [0.27,0.34] [0.36,0.59] [0.61,0.72];
m=15: [0.22,0.49] [0.76,0.84] [0.86,0.94] [1.72,1.78].
Frozen cluster predictions Delta=u_k/sqrt(m): pooled hit
rate 7/14=0.50 (E5, at the bar), recall 4/6=0.67 (E6).
m=15 is predicted well (5/8 hits, recall 3/3); m=7 poorly
above Delta~0.6 (2/6 hits, no bands observed where
Delta=0.91/1.10/1.34/1.69 were predicted — at m=7 the
high-u bands have not yet separated from the merged low
complex). **E4 FAILS**: held-out onset edge u_lo=0.70 at
m=7 (extra low band [0.27,0.34] below the predicted onset;
m=15 onset u=0.86 passes). Bar not moved; reading:
u-scaling predicts band positions where bands exist
(recall), but band existence/merging at intermediate m is
not captured — the series is necessary, not sufficient.

## Tail (Arm C, E9 PASS, E8 FAIL)

At (m=10, Delta=1.8) modes 16/24/32/40 are all stable
(ampmax~0.01) while the mode-4/8 band centred Delta=1.85
grows — the v0.3.0 tail is a low/mid-mode band, not
high-mode, and not jitter-only: fresh-seed jitter
vort(10,1.8)=0.559 (robustness 0.554), vort(10,1.5)=0.011
(E9). **E8 FAILS on its grid-point reading**: ampmax at
exactly Delta=1.80 is below 1 for modes 4/8 because the
band is [1.81,1.89]/[1.82,1.88] — the tail band centre is
1.85, not 1.80. Bar not moved. New high-mode bands exist
elsewhere: m=10 mode 40 grows at Delta=1.4 (ampmax 2.86,
stable 1.5-1.8); m=20 modes 32/40 grow at Delta=1.8
(4.18/3.90) — at m=20 the Delta=1.8 tail has both the
mode-4/8/16 band and high-mode growth behind it.

## Drift (Arm D, E10/E11 PASS)

Global-assignment tracker, eta=0, 8 trials/point
(vx_pos / vx_neg, sites/time):

    (5,0.50)   vort 2.14   +1.588 / -1.560
    (5,0.75)   vort 9.91   +0.641 / -0.640
    (5,1.00)   vort 3.65   +1.647 / -1.693
    (10,0.50)  vort 7.55   +0.523 / -0.527
    (10,0.75)  vort 4.71   +1.029 / -1.057
    (20,0.45)  vort 2.88   +1.171 / -1.153

Symmetry holds at every point (asymmetry <=3%, E10) —
the v0.1.1 correction carries into the inertial island.
Magnitude is non-monotone in Delta (E11): slow at the
dense island centre (0.64 at (5,0.75), vort 9.91), fast at
the sparse edges (1.57-1.67). Robustness seed: same
pattern (0.69 centre vs 1.63/1.59 edges); (10,0.75)
magnitude varies more across seeds (1.03 scored, 1.33
robustness). Drift speed anti-correlates with vortex
density across these points — stated as observation, not
a fitted law.

## dt guard (Arm E, E1 PASS)

dt=0.025 vs 0.05 membership agrees at 12/12 points,
ampmax identical to 0.001; the three dt=0.1-spurious
points are stable at both (0.013-0.029). dt=0.05 scored
protocol is converged for band membership; dt=0.1 is not
usable for growth bands (pilot finding, prereg).

## Reading

The island's fine structure is a band skeleton in
u=Delta*sqrt(m): onset edge u~0.95, centres following
u_k~(0.82+0.22k)^2, shared across modes at fixed m, with
mode selecting sub-band growth/merging. Out of sample in m
the skeleton predicts positions where bands exist
(recall 0.67, m=15 strong) but not band existence at
intermediate m (m=7 high bands absent, extra low band,
E4 FAIL). The high-shear tail is a real low/mid-mode band
centred Delta=1.85 at m=10 (E8 grid-point FAIL), with
genuine high-mode bands appearing at larger m. Drift is
symmetric under the corrected tracker and slowest where
vortices are densest.

## Sharpest next follow-on

Band existence vs m: map mode-4 bands at m=6,7,8,9,12 to
find where high-u bands separate from the merged complex
(the E4/E5 gap); derive the matching condition behind
sqrt(u_k) linear in k (slip harmonics vs mode frequency);
drift-density relation with a Delta scan at fixed m.
