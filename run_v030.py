# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Scored run v0.3.0. Usage: run_v030.py [seed_base] [out_json]

Frozen design/claims: prereg_v0.3.0.md. Island map + gamma
slices: jitter-IC, eta=0, dt=0.1 RK4 (validated in Arm E),
T=120 record 40..120 every 0.5, 4 trials/point. Growth arms:
deterministic perturbation protocol, dt=0.05, T=80.
"""

import json
import sys

import numpy as np

import shear
import shear3

TRIALS = 4
MS = [2.0, 3.0, 4.0, 5.0, 7.0, 10.0, 15.0, 20.0]
GROW_MS = [3.0, 5.0, 7.0, 10.0, 15.0, 20.0]
DS_MAP = [round(0.2 + 0.1 * i, 2) for i in range(17)]   # 0.2..1.8
DS_GROW = [round(0.25 + 0.05 * i, 2) for i in range(26)]  # 0.25..1.5
GAMMAS = [0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
CENTRES = [(5.0, 0.75), (10.0, 0.5)]
ISLAND_LEVEL = 1.0


def island_boundaries(ds, vs, level=ISLAND_LEVEL):
    """Delta_low / Delta_high by linear interpolation of the
    vort(Delta) crossing of `level` around the peak; None if
    peak below level. Width = high - low when both exist."""
    ds = np.asarray(ds, float)
    vs = np.asarray(vs, float)
    i = int(np.argmax(vs))
    if vs[i] < level:
        return None, None, None
    lo = shear3.crossing(ds[:i + 1], vs[:i + 1], level, +1)
    hi = shear3.crossing(ds[i:], vs[i:], level, -1)
    width = (hi - lo) if (lo is not None and hi is not None) else None
    return lo, hi, width


def resonance_fit(ms, peaks, fit_ms):
    """Fit Delta_peak models on fit_ms, predict the rest.
    Models: sqrt (c/sqrt(m)), inv (c/m), const (mean).
    Returns dict with c, predictions, held-out RMSE per model."""
    ms = np.asarray(ms, float)
    peaks = np.asarray(peaks, float)
    fit = np.array([m in fit_ms for m in ms])
    out = {}
    for name, basis in [("sqrt", 1.0 / np.sqrt(ms)),
                        ("inv", 1.0 / ms)]:
        c = float(np.sum(basis[fit] * peaks[fit])
                  / np.sum(basis[fit] ** 2))
        pred = c * basis
        out[name] = {"c": c, "pred": pred,
                     "rmse_held": float(np.sqrt(np.mean(
                         (pred[~fit] - peaks[~fit]) ** 2))),
                     "maxerr_held": float(np.max(np.abs(
                         pred[~fit] - peaks[~fit])))}
    c0 = float(np.mean(peaks[fit]))
    pred = np.full_like(peaks, c0)
    out["const"] = {"c": c0, "pred": pred,
                    "rmse_held": float(np.sqrt(np.mean(
                        (pred[~fit] - peaks[~fit]) ** 2))),
                    "maxerr_held": float(np.max(np.abs(
                        pred[~fit] - peaks[~fit])))}
    return out


def main():
    seed_base = int(sys.argv[1]) if len(sys.argv) > 1 else 701
    out_path = sys.argv[2] if len(sys.argv) > 2 else "results_v0.3.0.json"
    R = {"seed_base": seed_base, "trials": TRIALS, "arms": {}}

    # Arm A: island map (m, Delta), gamma=1, eta=0, dt=0.1
    pts = [(m, D, 1.0) for m in MS for D in DS_MAP]
    rng = np.random.default_rng(seed_base)
    res = shear3.run_grid(rng, pts, trials=TRIALS, dt=0.1, chunk=128)
    V = res["vort_mean"].reshape(len(MS), len(DS_MAP))
    SD = res["vort_sd"].reshape(len(MS), len(DS_MAP))
    A = {"ms": MS, "ds": DS_MAP,
         "vort": {f"m{m}": [float(x) for x in V[i]]
                  for i, m in enumerate(MS)},
         "vort_sd": {f"m{m}": [float(x) for x in SD[i]]
                     for i, m in enumerate(MS)},
         "per_trial": {f"m{m}_D{D}": [float(x) for x in
                                      res["per_trial"][i * len(DS_MAP) + j]]
                       for i, m in enumerate(MS)
                       for j, D in enumerate(DS_MAP)}}
    bounds, peaks = {}, {}
    for i, m in enumerate(MS):
        lo, hi, width = island_boundaries(DS_MAP, V[i])
        xp, yp, _ = shear3.parabolic_peak(DS_MAP, V[i])
        bounds[f"m{m}"] = {"delta_low": lo, "delta_high": hi,
                           "width": width}
        peaks[f"m{m}"] = {"delta_peak": xp, "vort_peak": yp}
    A["boundaries"] = bounds
    A["peaks"] = peaks
    # m_min(Delta): smallest m with vort >= level, interp in log m
    m_min = {}
    for j, D in enumerate(DS_MAP):
        col = V[:, j]
        if col.max() < ISLAND_LEVEL:
            m_min[str(D)] = None
        else:
            i = int(np.argmax(col >= ISLAND_LEVEL))
            if i == 0:
                m_min[str(D)] = MS[0]
            else:
                f = (ISLAND_LEVEL - col[i - 1]) / (col[i] - col[i - 1])
                m_min[str(D)] = float(np.exp(np.log(MS[i - 1])
                                             + f * (np.log(MS[i])
                                                    - np.log(MS[i - 1]))))
    A["m_min"] = m_min
    R["arms"]["map"] = A

    # Resonance: fit on m in {3,4,5,7}, held-out {10,15,20}
    # (m=2 excluded: island marginal/absent in v0.2.0)
    fit_ms = [3.0, 4.0, 5.0, 7.0]
    res_ms = [m for m in MS if m >= 3.0]
    res_peaks = [peaks[f"m{m}"]["delta_peak"] for m in res_ms]
    fits = resonance_fit(res_ms, res_peaks, fit_ms)
    R["resonance"] = {
        "ms": res_ms, "delta_peak": res_peaks, "fit_ms": fit_ms,
        "models": {k: {"c": v["c"],
                       "pred": [float(x) for x in v["pred"]],
                       "rmse_held": v["rmse_held"],
                       "maxerr_held": v["maxerr_held"]}
                   for k, v in fits.items()},
    }
    # Label-shuffle null: permute peaks vs m, refit sqrt model;
    # fraction of shuffles with held-out RMSE <= observed.
    rng_null = np.random.default_rng(seed_base + 777)
    obs = fits["sqrt"]["rmse_held"]
    better = 0
    n_shuf = 200
    for _ in range(n_shuf):
        perm = rng_null.permutation(res_peaks)
        f = resonance_fit(res_ms, list(perm), fit_ms)
        if f["sqrt"]["rmse_held"] <= obs:
            better += 1
    R["resonance"]["shuffle_null"] = {
        "n": n_shuf, "frac_rmse_le_observed": better / n_shuf}

    # Arm B: gamma slices at island centres
    pts = [(m, D, g) for (m, D) in CENTRES for g in GAMMAS]
    rng = np.random.default_rng(seed_base + 10000)
    res = shear3.run_grid(rng, pts, trials=TRIALS, dt=0.1, chunk=128)
    B = {}
    k = 0
    for (m, D) in CENTRES:
        B[f"m{m}_D{D}"] = {}
        for g in GAMMAS:
            B[f"m{m}_D{D}"][f"gamma{g}"] = {
                "vort": float(res["vort_mean"][k]),
                "vort_sd": float(res["vort_sd"][k]),
                "per_trial": [float(x) for x in res["per_trial"][k]]}
            k += 1
    R["arms"]["gamma"] = B

    # Arm C: growth scan (deterministic), mode 4, amp 0.01
    pts = [(m, D, 1.0, 4) for m in GROW_MS for D in DS_GROW]
    gs = shear3.growth_scan(pts, amp=0.01, chunk=128)
    C = {}
    for i, m in enumerate(GROW_MS):
        rows = gs[i * len(DS_GROW):(i + 1) * len(DS_GROW)]
        C[f"m{m}"] = {"ds": DS_GROW,
                      "ampmax": [r["ampmax"] for r in rows],
                      "t_cross": [r["t_cross"] for r in rows],
                      "vortmax": [r["vortmax"] for r in rows],
                      "growth_rate": [r["growth_rate"] for r in rows]}
        # fastest-growth Delta: parabolic peak of 1/t_cross
        inv = [1.0 / r["t_cross"] if r["t_cross"] else 0.0
               for r in rows]
        xp, yp, _ = shear3.parabolic_peak(DS_GROW, inv)
        C[f"m{m}"]["delta_fast"] = xp if yp > 0 else None
        spikes = [DS_GROW[j] for j, r in enumerate(rows)
                  if r["ampmax"] >= 1.0]
        C[f"m{m}"]["spikes"] = spikes
        C[f"m{m}"]["first_spike"] = spikes[0] if spikes else None
    R["arms"]["growth"] = C

    # Arm D: mode spectrum at m=5 centre/edges, m=10 centre/edges
    mode_pts = [(m, D, 1.0, mode)
                for (m, D) in [(5.0, 0.4), (5.0, 0.5), (5.0, 0.75),
                               (5.0, 1.1), (5.0, 1.5),
                               (10.0, 0.35), (10.0, 0.5), (10.0, 0.75),
                               (10.0, 1.1)]
                for mode in [1, 2, 4, 8, 16, 24, 32]]
    gs = shear3.growth_scan(mode_pts, amp=0.01, chunk=128)
    Dd = {}
    for (m, D, g, mode), r in zip(mode_pts, gs):
        Dd.setdefault(f"m{m}_D{D}", {})[f"mode{mode}"] = r
    R["arms"]["modes"] = Dd

    # Arm E: dt validation, same jitter dt=0.05 vs 0.1
    e_pts = [(5.0, 0.7, 1.0), (5.0, 0.8, 1.0),
             (10.0, 0.5, 1.0), (3.0, 0.9, 1.0)]
    rng = np.random.default_rng(seed_base + 20000)
    th0 = rng.normal(0, shear.SIG0, (len(e_pts) * TRIALS,
                                     shear.LY, shear.LX))
    E = {}
    for dt in [0.05, 0.1]:
        res = shear3.run_grid(np.random.default_rng(0), e_pts,
                              trials=TRIALS, dt=dt, th0=th0, chunk=128)
        E[f"dt{dt}"] = {f"m{m}_D{D}": float(res["vort_mean"][j])
                        for j, (m, D, g) in enumerate(e_pts)}
    R["arms"]["dt_validation"] = E

    # Frozen claims (prereg_v0.3.0.md)
    def v(m, D):
        return float(V[MS.index(m), DS_MAP.index(D)])

    def tc(m, D):
        return C[f"m{m}"]["t_cross"][DS_GROW.index(D)]

    def am(m, D):
        return C[f"m{m}"]["ampmax"][DS_GROW.index(D)]

    claims = {
        # D1 restabilization at high shear, every m
        "D1": all(v(m, 1.8) <= 0.5 and v(m, 1.5) <= 0.5 for m in MS),
        # D2 no island at low shear, every m
        "D2": all(v(m, 0.2) <= 0.5 for m in MS),
        # D3 island nonempty (peak >= level) for m >= 4
        "D3": all(peaks[f"m{m}"]["vort_peak"] >= ISLAND_LEVEL
                  for m in MS if m >= 4.0),
        # D4 Delta_peak strictly falls m=5 -> 10 -> 20
        "D4": (peaks["m5.0"]["delta_peak"]
               > peaks["m10.0"]["delta_peak"]
               > peaks["m20.0"]["delta_peak"]),
        # D5 resonance held-out accuracy (sqrt model)
        "D5": fits["sqrt"]["maxerr_held"] <= 0.15,
        # D6 sqrt beats inv and const on held-out RMSE
        "D6": (fits["sqrt"]["rmse_held"] < fits["inv"]["rmse_held"]
               and fits["sqrt"]["rmse_held"]
               < fits["const"]["rmse_held"]),
        # D7 shuffle null: observed fit beats >=95% of shuffles
        "D7": R["resonance"]["shuffle_null"]["frac_rmse_le_observed"]
              <= 0.05,
        # D8 mode-4 growth is narrow-band in Delta at m=5
        "D8": 1 <= len(C["m5.0"]["spikes"]) <= 8,
        # D9 growth centre vs far outside at m=5, mode 4
        "D9": (am(5.0, 0.5) >= 1.0 and am(5.0, 0.25) <= 0.05
               and am(5.0, 1.5) <= 0.05),
        # D10 unstable mode band shifts up with Delta at m=5
        "D10": (Dd["m5.0_D0.5"]["mode4"]["ampmax"] >= 1.0
                and Dd["m5.0_D0.5"]["mode16"]["ampmax"] <= 0.05
                and Dd["m5.0_D0.75"]["mode4"]["ampmax"] <= 0.05
                and Dd["m5.0_D0.75"]["mode16"]["ampmax"] >= 1.0),
        # D11 exit edge: no tested mode grows at m=5, Delta=1.5
        "D11": all(Dd["m5.0_D1.5"][f"mode{mode}"]["ampmax"] <= 0.05
                   for mode in [1, 2, 4, 8, 16, 24, 32]),
        # D12 gamma window at both centres
        "D12": all(B[f"m{m}_D{D}"]["gamma2.0"]["vort"] <= 0.5
                   and B[f"m{m}_D{D}"]["gamma0.5"]["vort"] >= 2.0
                   and B[f"m{m}_D{D}"]["gamma0.2"]["vort"]
                   < B[f"m{m}_D{D}"]["gamma0.5"]["vort"]
                   for (m, D) in CENTRES),
        # D13 dt=0.1 map validation vs dt=0.05 same jitter
        "D13": all(abs(E["dt0.1"][k] - E["dt0.05"][k])
                   <= 0.3 * E["dt0.05"][k] + 0.2 for k in E["dt0.05"]),
        # D14 first mode-4 spike Delta falls with m
        "D14": (C["m5.0"]["first_spike"] is not None
                and C["m10.0"]["first_spike"] is not None
                and C["m20.0"]["first_spike"] is not None
                and C["m10.0"]["first_spike"] < C["m5.0"]["first_spike"]
                and C["m20.0"]["first_spike"]
                <= C["m10.0"]["first_spike"]),
    }
    R["claims"] = {k: bool(x) for k, x in claims.items()}
    R["score"] = f"{sum(claims.values())}/{len(claims)}"
    with open(out_path, "w") as f:
        json.dump(R, f, indent=2, sort_keys=True)
        f.write("\n")
    print(R["score"], R["claims"])


if __name__ == "__main__":
    main()
