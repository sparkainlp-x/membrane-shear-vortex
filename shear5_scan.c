/* Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) */
/* SPDX-License-Identifier: AGPL-3.0-only */
/* Shear-vortex v0.5.0 growth scanner (C twin of shear5.py).
 *
 * Same protocol as shear4/shear5 growth scan: x-uniform base
 * state prep (T_prep=200, dt=0.05, RK4), deterministic
 * interface perturbation amp=0.01, full strip LX=96 x ly,
 * RK4 dt=0.05, T=80, eta=0, K=1. Records jump-mode amplitude
 * every 0.25; outputs ampmax and t_cross (rolling-max
 * envelope, window 20 records, first reach of 0.2; -1 if
 * never). Exists for speed only; ampmax equivalence vs
 * shear5.growth_scan_ly is tested (test_shear5.py).
 *
 * Usage: shear5_scan < points.txt > results.txt
 * Input lines:  m Delta gamma mode ly
 * Output lines: m Delta gamma mode ly ampmax t_cross
 * Points are processed in parallel (OpenMP) and printed in
 * input order. Deterministic per point.
 *
 * Classical toy only; see shear5.py honest limits.
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define LX 96
#define LYMAX 64
#define DT 0.05
#define T_RUN 80.0
#define T_PREP 200.0
#define AMP 0.01
#define REC_EVERY_STEPS 5 /* 0.25 / 0.05 */

static double wrap(double a) {
    double r = fmod(a + M_PI, 2.0 * M_PI);
    if (r < 0) r += 2.0 * M_PI;
    return r - M_PI;
}

/* Lean force, same algebra as shear4._force_lean:
 * A[y][x] = sin(th[y][x+1]-th[y][x]) (periodic x)
 * B[y][x] = sin(th[y+1][x]-th[y][x]) for y < ly-1
 * F = A - roll(A,1,x) + (B[y] - B[y-1]) + om[y], open y. */
static void force(const double *th, const double *om, int ly,
                  double *F, double *A, double *B) {
    for (int y = 0; y < ly; y++) {
        const double *row = th + y * LX;
        double *a = A + y * LX;
        for (int x = 0; x < LX - 1; x++) a[x] = sin(row[x + 1] - row[x]);
        a[LX - 1] = sin(row[0] - row[LX - 1]);
    }
    for (int y = 0; y < ly - 1; y++) {
        const double *r0 = th + y * LX;
        const double *r1 = th + (y + 1) * LX;
        double *b = B + y * LX;
        for (int x = 0; x < LX; x++) b[x] = sin(r1[x] - r0[x]);
    }
    for (int y = 0; y < ly; y++) {
        const double *a = A + y * LX;
        double *f = F + y * LX;
        double o = om[y];
        for (int x = 0; x < LX; x++) {
            double v = a[x] - a[(x + LX - 1) % LX] + o;
            if (y < ly - 1) v += B[y * LX + x];
            if (y > 0) v -= B[(y - 1) * LX + x];
            f[x] = v;
        }
    }
}

typedef struct {
    double m, delta, gamma;
    int mode, ly;
    double ampmax, t_cross;
} Point;

static void run_point(Point *p) {
    int ly = p->ly;
    double om[LYMAX], rows[LYMAX], vrows[LYMAX];
    for (int y = 0; y < ly; y++)
        om[y] = (y < ly / 2 ? -0.5 : 0.5) * p->delta;
    /* Base-state prep: 1D row dynamics, RK4, from rest. */
    memset(rows, 0, sizeof rows);
    memset(vrows, 0, sizeof vrows);
    int nprep = (int)(T_PREP / DT + 0.5);
    double th1[LYMAX], v1[LYMAX];
    for (int s = 0; s < nprep; s++) {
        double k1t[LYMAX], k1v[LYMAX], k2t[LYMAX], k2v[LYMAX];
        double k3t[LYMAX], k3v[LYMAX], k4t[LYMAX], k4v[LYMAX];
        double *ks_t[4] = {k1t, k2t, k3t, k4t};
        double *ks_v[4] = {k1v, k2v, k3v, k4v};
        for (int st = 0; st < 4; st++) {
            double c = (st == 0) ? 0.0 : (st == 3 ? DT : 0.5 * DT);
            for (int y = 0; y < ly; y++) {
                th1[y] = rows[y] + (st ? c * ks_t[st - 1][y] : 0.0);
                v1[y] = vrows[y] + (st ? c * ks_v[st - 1][y] : 0.0);
            }
            for (int y = 0; y < ly; y++) {
                double f = om[y];
                if (y > 0) f += sin(th1[y - 1] - th1[y]);
                if (y < ly - 1) f += sin(th1[y + 1] - th1[y]);
                ks_t[st][y] = v1[y];
                ks_v[st][y] = (f - p->gamma * v1[y]) / p->m;
            }
        }
        for (int y = 0; y < ly; y++) {
            rows[y] += DT / 6 * (k1t[y] + 2 * k2t[y] + 2 * k3t[y] + k4t[y]);
            vrows[y] += DT / 6 * (k1v[y] + 2 * k2v[y] + 2 * k3v[y] + k4v[y]);
        }
    }
    /* Full strip. */
    int n = ly * LX;
    double *th = malloc(n * sizeof(double));
    double *v = malloc(n * sizeof(double));
    double *th2 = malloc(n * sizeof(double));
    double *v2 = malloc(n * sizeof(double));
    double *F = malloc(n * sizeof(double));
    double *A = malloc(n * sizeof(double));
    double *B = malloc(n * sizeof(double));
    double *k1v = malloc(n * sizeof(double));
    double *k2v = malloc(n * sizeof(double));
    double *k3v = malloc(n * sizeof(double));
    double *k4v = malloc(n * sizeof(double));
    double *k1t = malloc(n * sizeof(double));
    double *k2t = malloc(n * sizeof(double));
    double *k3t = malloc(n * sizeof(double));
    double *k4t = malloc(n * sizeof(double));
    for (int y = 0; y < ly; y++) {
        double sgn, d;
        if (y >= ly / 2) { sgn = 0.5; d = y - ly / 2; }
        else { sgn = -0.5; d = ly / 2 - 1 - y; }
        double env = AMP * sgn * exp(-d / 2.0);
        for (int x = 0; x < LX; x++) {
            th[y * LX + x] = rows[y]
                + env * cos(2.0 * M_PI * p->mode * x / LX);
            v[y * LX + x] = vrows[y];
        }
    }
    double cosk[LX], sink[LX];
    for (int x = 0; x < LX; x++) {
        double ph = 2.0 * M_PI * p->mode * x / LX;
        cosk[x] = cos(ph);
        sink[x] = sin(ph);
    }
    int nsteps = (int)(T_RUN / DT + 0.5);
    int nrec = nsteps / REC_EVERY_STEPS;
    double *amps = malloc(nrec * sizeof(double));
    int fi = 0;
    double inv_m = 1.0 / p->m;
    for (int s = 0; s < nsteps; s++) {
        /* k1 */
        force(th, om, ly, F, A, B);
        for (int i = 0; i < n; i++) {
            k1t[i] = v[i];
            k1v[i] = (F[i] - p->gamma * v[i]) * inv_m;
            th2[i] = th[i] + 0.5 * DT * k1t[i];
            v2[i] = v[i] + 0.5 * DT * k1v[i];
        }
        force(th2, om, ly, F, A, B);
        for (int i = 0; i < n; i++) {
            k2t[i] = v2[i];
            k2v[i] = (F[i] - p->gamma * v2[i]) * inv_m;
            th2[i] = th[i] + 0.5 * DT * k2t[i];
            v2[i] = v[i] + 0.5 * DT * k2v[i];
        }
        force(th2, om, ly, F, A, B);
        for (int i = 0; i < n; i++) {
            k3t[i] = v2[i];
            k3v[i] = (F[i] - p->gamma * v2[i]) * inv_m;
            th2[i] = th[i] + DT * k3t[i];
            v2[i] = v[i] + DT * k3v[i];
        }
        force(th2, om, ly, F, A, B);
        for (int i = 0; i < n; i++) {
            k4t[i] = v2[i];
            k4v[i] = (F[i] - p->gamma * v2[i]) * inv_m;
            th[i] += DT / 6 * (k1t[i] + 2 * k2t[i] + 2 * k3t[i] + k4t[i]);
            v[i] += DT / 6 * (k1v[i] + 2 * k2v[i] + 2 * k3v[i] + k4v[i]);
        }
        if ((s + 1) % REC_EVERY_STEPS == 0) {
            double jump[LX], mean = 0.0;
            for (int x = 0; x < LX; x++) {
                jump[x] = wrap(th[(ly / 2) * LX + x]
                               - th[(ly / 2 - 1) * LX + x]);
                mean += jump[x];
            }
            mean /= LX;
            double re = 0.0, im = 0.0;
            for (int x = 0; x < LX; x++) {
                double j = jump[x] - mean;
                re += j * cosk[x];
                im -= j * sink[x];
            }
            re /= LX; im /= LX;
            amps[fi++] = 2.0 * sqrt(re * re + im * im);
        }
    }
    double ampmax = 0.0;
    for (int i = 0; i < fi; i++)
        if (amps[i] > ampmax) ampmax = amps[i];
    double t_cross = -1.0;
    for (int i = 0; i < fi; i++) {
        double env = 0.0;
        int lo = i - 19 < 0 ? 0 : i - 19;
        for (int j = lo; j <= i; j++)
            if (amps[j] > env) env = amps[j];
        if (env >= 0.2) { t_cross = 0.25 * (i + 1); break; }
    }
    p->ampmax = ampmax;
    p->t_cross = t_cross;
    free(th); free(v); free(th2); free(v2); free(F); free(A); free(B);
    free(k1v); free(k2v); free(k3v); free(k4v);
    free(k1t); free(k2t); free(k3t); free(k4t); free(amps);
}

int main(void) {
    int cap = 1024, npts = 0;
    Point *pts = malloc(cap * sizeof(Point));
    double m, delta, gamma;
    int mode, ly;
    while (scanf("%lf %lf %lf %d %d", &m, &delta, &gamma, &mode, &ly) == 5) {
        if (npts == cap) {
            cap *= 2;
            pts = realloc(pts, cap * sizeof(Point));
        }
        pts[npts].m = m;
        pts[npts].delta = delta;
        pts[npts].gamma = gamma;
        pts[npts].mode = mode;
        pts[npts].ly = ly;
        npts++;
    }
#pragma omp parallel for schedule(dynamic, 4)
    for (int i = 0; i < npts; i++) run_point(&pts[i]);
    for (int i = 0; i < npts; i++)
        printf("%.17g %.17g %.17g %d %d %.17g %.17g\n",
               pts[i].m, pts[i].delta, pts[i].gamma, pts[i].mode,
               pts[i].ly, pts[i].ampmax, pts[i].t_cross);
    free(pts);
    return 0;
}
