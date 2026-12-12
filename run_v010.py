# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Scored run v0.1.0. Usage: run_v010.py [seed_base] [out_json]"""

import json
import sys

import numpy as np

import shear
from shear import run, summarize, track, vortices, TRIALS


def trials(seed_base, offset, **kw):
    outs = []
    for i in range(TRIALS):
        rng = np.random.default_rng(seed_base + offset * 100 + i)
        frames, _ = run(rng, **kw)
        outs.append(summarize(frames))
    return {k: float(np.mean([o[k] for o in outs])) for k in outs[0]}


def main():
    seed_base = int(sys.argv[1]) if len(sys.argv) > 1 else 301
    out_path = sys.argv[2] if len(sys.argv) > 2 else "results_v0.1.0.json"
    R = {"seed_base": seed_base, "trials": TRIALS, "arms": {}}

    # Arm A shear sweep
    sweep = {}
    for j, D in enumerate([0, 0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.5, 2, 3]):
        sweep[str(D)] = trials(seed_base, j, delta=D)
    R["arms"]["shear_sweep"] = sweep

    # Arm B drift + persistence
    drift = {}
    for j, D in enumerate([2.0, -2.0, 0.5]):
        trs = []
        for i in range(TRIALS):
            rng = np.random.default_rng(seed_base + 1000 + j * 100 + i)
            frames, _ = run(rng, delta=D, T=160.0, rec_every=0.25)
            trs.append(track(frames))
        drift[str(D)] = {k: float(np.mean([t[k] for t in trs])) for k in trs[0]}
    R["arms"]["drift"] = drift

    # Arm C controls
    R["arms"]["no_noise"] = trials(seed_base, 20, delta=2.0, eta=0.0)
    R["arms"]["kint0"] = trials(seed_base, 21, delta=2.0, k_int=0.0)
    R["arms"]["kint1"] = trials(seed_base, 22, delta=2.0, k_int=1.0)

    # Arm D coupling sweep
    R["arms"]["coupling_sweep"] = {
        str(K): trials(seed_base, 30 + j, delta=1.0, K=K)
        for j, K in enumerate([0.3, 0.6, 1.0, 1.5, 2.0])}

    # Arm E heat sweep
    R["arms"]["heat_sweep"] = {
        str(e): trials(seed_base, 40 + j, delta=2.0, eta=e)
        for j, e in enumerate([0.0, 0.3, 0.6, 1.0])}

    # Arm F shear cycle hysteresis
    def ramp(t):
        return 2 * t / 80 if t < 80 else max(0.0, 2 - 2 * (t - 80) / 80)
    bins = {}
    for lo, hi in [(0.4, 0.6), (0.9, 1.1), (1.4, 1.6)]:
        up_all, dn_all = [], []
        for i in range(TRIALS):
            rng = np.random.default_rng(seed_base + 5000 + i)
            frames, ds = run(rng, delta=0, T=160.0, record_from=5.0,
                             rec_every=1.0, ramp=ramp)
            counts = np.array([np.sum(np.abs(vortices(th))) for th in frames])
            ts = np.arange(len(frames)) + 5
            m = (ds >= lo) & (ds <= hi)
            up_all.append(np.mean(counts[m & (ts < 80)]))
            dn_all.append(np.mean(counts[m & (ts >= 80)]))
        bins[f"{lo}-{hi}"] = {"up": float(np.mean(up_all)),
                              "down": float(np.mean(dn_all))}
    R["arms"]["hysteresis"] = bins

    # Frozen claims (prereg_v0.1.0.md)
    sw = sweep
    vorts = [sw[str(D)]["vort"] for D in [0, 0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.5, 2, 3]]
    roughs = [sw[str(D)]["rough"] for D in [0, 0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.5, 2, 3]]
    corr = float(np.corrcoef(vorts, roughs)[0, 1])
    R["corr_vort_rough"] = corr
    claims = {
        "C1": sw["0.1"]["vort"] <= 0.5 and sw["0.5"]["vort"] >= 2.0,
        "C2": sw["2"]["vort"] >= sw["0.5"]["vort"] + 1.0,
        "C3": sw["2"]["rough"] >= 2 * sw["0"]["rough"]
              and sw["2"]["r_int"] <= sw["0"]["r_int"] - 0.15,
        "C4": corr >= 0.8,
        "C5": drift["2.0"]["vx_pos"] >= 0.8 and drift["2.0"]["vx_neg"] <= -0.8,
        "C6": drift["-2.0"]["vx_pos"] <= -0.8 and drift["-2.0"]["vx_neg"] >= 0.8,
        "C7": sw["0"]["vort"] <= 0.5,
        "C8": R["arms"]["no_noise"]["vort"] <= 0.5,
        "C9": drift["0.5"]["lifetime_mean"] >= 1.5 * drift["2.0"]["lifetime_mean"],
        "C10": R["arms"]["coupling_sweep"]["0.3"]["vort"]
               >= 2 * R["arms"]["coupling_sweep"]["2.0"]["vort"],
        "C11": R["arms"]["heat_sweep"]["1.0"]["vort"]
               >= R["arms"]["heat_sweep"]["0.3"]["vort"] + 2,
        "C12": bins["0.4-0.6"]["down"] >= bins["0.4-0.6"]["up"] + 2,
        "C13": abs(R["arms"]["kint0"]["vort"] - R["arms"]["kint1"]["vort"])
               <= 0.25 * R["arms"]["kint1"]["vort"],
        "C14": sw["2"]["vort_band_frac"] >= 0.8,
    }
    R["claims"] = {k: bool(v) for k, v in claims.items()}
    R["score"] = f"{sum(claims.values())}/{len(claims)}"
    with open(out_path, "w") as f:
        json.dump(R, f, indent=2, sort_keys=True)
        f.write("\n")
    print(R["score"], R["claims"])


if __name__ == "__main__":
    main()
