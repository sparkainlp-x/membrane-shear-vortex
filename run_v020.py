# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Scored run v0.2.0. Usage: run_v020.py [seed_base] [out_json]

Frozen design/claims: prereg_v0.2.0.md. Stochastic arms use
batched trials (8/point), dt=0.05 RK4, gamma=1, K=1, eta=0
unless stated, T=120 record 40..120 every 0.5.
"""

import json
import sys

import numpy as np

import shear
import shear2
from shear import frame_metrics, track

TRIALS = 8
DT = 0.05


def batch_summary(seed_base, offset, delta, **kw):
    rng = np.random.default_rng(seed_base + offset * 100)
    fr = shear2.run_batch(rng, delta, batch=TRIALS, dt=DT, **kw)
    outs = [shear.summarize(fr[i]) for i in range(TRIALS)]
    out = {k: float(np.mean([o[k] for o in outs])) for k in outs[0]}
    out["vort_sd"] = float(np.std([o["vort"] for o in outs]))
    # persistence windows (frames recorded 40..120 every 0.5)
    counts = np.array([[frame_metrics(f)["vort"] for f in fr[i]]
                       for i in range(TRIALS)])
    half = counts.shape[1] // 2
    out["vort_win_early"] = float(np.mean(counts[:, :half]))
    out["vort_win_late"] = float(np.mean(counts[:, half:]))
    return out


def growth_point(delta, m, mode=4, amp=0.01, dt=DT):
    g = shear2.growth_run(delta, m, mode=mode, amp=amp, T=80.0, dt=dt)
    rate, n = shear2.fit_growth_rate(g["times"], g["amps"])
    tnuc = float(g["times"][np.argmax(g["vorts"] > 0)]) \
        if (g["vorts"] > 0).any() else None
    return {"ampmax": float(g["amps"].max()),
            "growth_rate": None if np.isnan(rate) else rate,
            "growth_n": n, "t_nuc": tnuc,
            "vortmax": float(g["vorts"].max())}


def main():
    seed_base = int(sys.argv[1]) if len(sys.argv) > 1 else 501
    out_path = sys.argv[2] if len(sys.argv) > 2 else "results_v0.2.0.json"
    R = {"seed_base": seed_base, "trials": TRIALS, "dt": DT, "arms": {}}

    # Arm A: (m, Delta) map at eta=0
    A = {}
    off = 0
    for m in [0.2, 1.0, 2.0, 5.0, 10.0]:
        for D in [0.25, 0.5, 0.75, 1.0, 1.5, 2.0]:
            A[f"m{m}_D{D}"] = batch_summary(seed_base, off, D, m=m, eta=0.0)
            off += 1
    R["arms"]["map"] = A

    # Arm B: growth protocol (deterministic)
    B = {}
    for m, D in [(0.2, 0.5), (1.0, 0.5), (5.0, 0.5), (10.0, 0.5),
                 (5.0, 0.1), (5.0, 1.0), (5.0, 2.0), (1.0, 2.0)]:
        B[f"m{m}_D{D}"] = growth_point(D, m)
    for mode in [1, 2, 8, 16]:
        B[f"mode{mode}"] = growth_point(0.5, 5.0, mode=mode)
    for amp in [0.001, 0.1]:
        B[f"amp{amp}"] = growth_point(0.5, 5.0, amp=amp)
    B["zero_pert"] = growth_point(0.5, 10.0, amp=0.0)
    R["arms"]["growth"] = B

    # Arm C: controls
    C = {}
    for j, D in enumerate([0.5, 2.0]):
        outs = []
        for i in range(TRIALS):
            rng = np.random.default_rng(seed_base + 10000 + j * 100 + i)
            frames, _ = shear.run(rng, delta=D, eta=0.0)
            outs.append(shear.summarize(frames))
        C[f"m0_D{D}"] = {k: float(np.mean([o[k] for o in outs]))
                         for k in outs[0]}
    C["m0.05_D0.5_eta0"] = batch_summary(seed_base, 100, 0.5, m=0.05, eta=0.0)
    C["m0.05_D2_eta0.6"] = batch_summary(seed_base, 101, 2.0, m=0.05, eta=0.6)
    R["arms"]["controls"] = C

    # Arm D: drift at eta=0
    Dd = {}
    for j, D in enumerate([0.5, -0.5]):
        rng = np.random.default_rng(seed_base + 20000 + j * 100)
        fr = shear2.run_batch(rng, D, batch=TRIALS, m=5.0, eta=0.0,
                              T=200.0, dt=DT, record_from=80.0,
                              rec_every=0.25)
        trs = [track(fr[i], dt_rec=0.25) for i in range(TRIALS)]
        d = {k: float(np.mean([t[k] for t in trs])) for k in trs[0]}
        d["vort"] = float(np.mean([frame_metrics(f)["vort"]
                                   for i in range(TRIALS) for f in fr[i]]))
        Dd[str(D)] = d
    R["arms"]["drift"] = Dd

    # Arm E: noise interplay
    E = {}
    off = 200
    for m, D in [(5.0, 0.5), (1.0, 2.0)]:
        for eta in [0.3, 0.6, 1.0]:
            E[f"m{m}_D{D}_eta{eta}"] = batch_summary(
                seed_base, off, D, m=m, eta=eta)
            off += 1
    R["arms"]["noise"] = E

    # Arm F: damping sweep
    F = {}
    off = 300
    for gam in [0.2, 0.5, 2.0, 4.0]:
        F[f"gamma{gam}"] = batch_summary(seed_base, off, 0.5, m=5.0,
                                         gamma=gam, eta=0.0)
        off += 1
    R["arms"]["damping"] = F

    # Arm G: dt-halving
    rng = np.random.default_rng(seed_base + 40000)
    fr = shear2.run_batch(rng, 0.5, batch=TRIALS, m=10.0, eta=0.0, dt=0.025)
    outs = [shear.summarize(fr[i]) for i in range(TRIALS)]
    G = {"m10_D0.5_dt0.025": {k: float(np.mean([o[k] for o in outs]))
                              for k in outs[0]},
         "growth_dt0.025": growth_point(0.5, 5.0, dt=0.025)}
    R["arms"]["dt_halving"] = G

    # Scalloping correlation at m=5 across Delta (Arm A)
    Ds = [0.25, 0.5, 0.75, 1.0, 1.5, 2.0]
    vorts = [A[f"m5.0_D{D}"]["vort"] for D in Ds]
    roughs = [A[f"m5.0_D{D}"]["rough"] for D in Ds]
    corr = float(np.corrcoef(vorts, roughs)[0, 1])
    R["corr_vort_rough_m5"] = corr

    # Frozen claims (prereg_v0.2.0.md)
    def v(m, D):
        return A[f"m{m}_D{D}"]["vort"]

    claims = {
        "C1": v(5.0, 0.5) >= 1.0,
        "C2": v(0.2, 0.5) <= 0.5 and v(10.0, 0.5) >= 3.0,
        "C3": v(5.0, 2.0) <= 0.5 and v(5.0, 0.75) >= v(5.0, 2.0) + 2,
        "C4": B["m5.0_D0.5"]["ampmax"] >= 1.0,
        "C5": (B["m5.0_D0.5"]["growth_rate"] or 0) >= 0.005,
        "C6": B["m5.0_D2.0"]["ampmax"] <= 0.05
              and B["m0.2_D0.5"]["ampmax"] <= 0.05
              and B["m5.0_D0.1"]["ampmax"] <= 0.05,
        "C7": B["amp0.001"]["ampmax"] >= 1.0,
        "C8": B["zero_pert"]["ampmax"] <= 1e-9
              and B["zero_pert"]["vortmax"] == 0,
        "C9": C["m0_D0.5"]["vort"] <= 0.5
              and C["m0.05_D0.5_eta0"]["vort"] <= 0.5,
        "C10": 3 <= C["m0.05_D2_eta0.6"]["vort"] <= 10,
        "C11": Dd["0.5"]["vx_pos"] >= 0.4 and Dd["0.5"]["vx_neg"] <= -0.4,
        "C12": Dd["-0.5"]["vx_pos"] <= -0.4 and Dd["-0.5"]["vx_neg"] >= 0.4,
        "C13": corr >= 0.8,
        "C14": E["m5.0_D0.5_eta1.0"]["vort"] >= v(5.0, 0.5) + 2
               and v(5.0, 0.5) >= 1.0,
        "C15": F["gamma2.0"]["vort"] <= 0.5 and F["gamma0.5"]["vort"] >= 2.0,
        "C16": abs(v(10.0, 0.5) - G["m10_D0.5_dt0.025"]["vort"])
               <= 0.3 * G["m10_D0.5_dt0.025"]["vort"],
        "C17": A["m5.0_D0.5"]["vort_win_late"]
               >= A["m5.0_D0.5"]["vort_win_early"],
    }
    R["claims"] = {k: bool(x) for k, x in claims.items()}
    R["score"] = f"{sum(claims.values())}/{len(claims)}"
    with open(out_path, "w") as f:
        json.dump(R, f, indent=2, sort_keys=True)
        f.write("\n")
    print(R["score"], R["claims"])


if __name__ == "__main__":
    main()
