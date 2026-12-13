# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Scored run v0.4.0. Usage: run_v040.py [seed_base] [out_json]

Frozen design/claims: prereg_v0.4.0.md. Growth arms:
deterministic perturbation protocol, dt=0.05, T=80.
Stochastic arms (tail jitter, drift): fresh seeds from
seed_base. Deterministic growth results are cached in
/tmp/shear_v040_cache.json keyed by (m, Delta, mode, dt) so
interrupted runs resume; cached values are exact outputs of
shear4.growth_scan_fast at those parameters.
"""

import json
import os
import sys

import numpy as np

import shear
import shear2
import shear3
import shear4
import validate_v011 as val

DS = [round(0.20 + 0.05 * i, 2) for i in range(35)]  # 0.20..1.90
MAP_MS = [5.0, 10.0, 20.0]
MODES = [2, 4, 8, 16]
HELD_MS = [7.0, 15.0]
# Frozen pilot cluster centres in u = Delta*sqrt(m)
# (prereg_v0.4.0.md).
U_CLUSTERS = [1.112, 1.501, 2.416, 2.907, 3.544, 4.472,
              5.850, 6.708, 8.050]
DRIFT_PTS = [(5.0, 0.5), (5.0, 0.75), (5.0, 1.0),
             (10.0, 0.5), (10.0, 0.75), (20.0, 0.45)]
CACHE_PATH = "/tmp/shear_v040_cache.json"


def load_cache():
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH) as f:
            return json.load(f)
    return {}


def growth_cached(cache, points, dt=0.05):
    """points: list of (m, delta, gamma, mode). Returns result
    dicts in order, computing and caching missing points."""
    out = [None] * len(points)
    missing = []
    for i, (m, D, g, mode) in enumerate(points):
        key = f"{m}|{D}|{mode}|{dt}"
        if key in cache:
            out[i] = cache[key]
        else:
            missing.append(i)
    if missing:
        pts = [points[i] for i in missing]
        res = shear4.growth_scan_fast(pts, dt=dt, chunk=35)
        for i, r in zip(missing, res):
            m, D, g, mode = points[i]
            cache[f"{m}|{D}|{mode}|{dt}"] = r
            out[i] = r
        with open(CACHE_PATH, "w") as f:
            json.dump(cache, f)
    return out


def band_row(cache, m, mode):
    pts = [(m, D, 1.0, mode) for D in DS]
    res = growth_cached(cache, pts)
    amp = [r["ampmax"] for r in res]
    bands = shear4.spike_bands(DS, amp)
    return {
        "ds": DS,
        "ampmax": amp,
        "t_cross": [r["t_cross"] for r in res],
        "vortmax": [r["vortmax"] for r in res],
        "bands": [{"lo": lo, "hi": hi, "centre": c,
                   "u_centre": c * np.sqrt(m),
                   "width_u": (hi - lo) * np.sqrt(m)}
                  for lo, hi, c in bands],
    }


def cluster_centres(u_vals, gap=0.35):
    u = sorted(u_vals)
    clusters, cur = [], [u[0]]
    for x in u[1:]:
        if x - cur[-1] <= gap:
            cur.append(x)
        else:
            clusters.append(cur)
            cur = [x]
    clusters.append(cur)
    return [float(np.mean(c)) for c in clusters], clusters


def main():
    seed_base = int(sys.argv[1]) if len(sys.argv) > 1 else 901
    out_path = sys.argv[2] if len(sys.argv) > 2 else "results_v0.4.0.json"
    R = {"seed_base": seed_base, "arms": {}}
    cache = load_cache()

    # Arm A: band map m x mode
    A = {}
    for m in MAP_MS:
        for mode in MODES:
            A[f"m{m}_mode{mode}"] = band_row(cache, m, mode)
            print("A", m, mode, len(A[f"m{m}_mode{mode}"]["bands"]),
                  "bands", flush=True)
    # slip rates for the map ms
    A_slip = {f"m{m}": [shear4.slip_rate(D, m) for D in DS]
              for m in MAP_MS + HELD_MS}
    R["arms"]["map"] = A
    R["slip"] = {"ds": DS, "omega": A_slip}

    # Arm B: held-out m, mode 4
    B = {}
    for m in HELD_MS:
        B[f"m{m}_mode4"] = band_row(cache, m, 4)
        print("B", m, len(B[f"m{m}_mode4"]["bands"]), "bands",
              flush=True)
    R["arms"]["held_out"] = B

    # Held-out scoring vs frozen cluster predictions
    held = {}
    hits = preds = recalls = bands_n = 0
    for m in HELD_MS:
        pred = [u / np.sqrt(m) for u in U_CLUSTERS
                if 0.2 <= u / np.sqrt(m) <= 1.9]
        obs = B[f"m{m}_mode4"]["bands"]
        hit = [any(b["lo"] - 0.05 <= p <= b["hi"] + 0.05
                   for b in obs) for p in pred]
        narrow = [b for b in obs if b["width_u"] <= 0.6]
        rec = [any(abs(p - b["centre"]) <= 0.08 for p in pred)
               for b in narrow]
        held[f"m{m}"] = {"pred_centres": pred, "hits": hit,
                         "narrow_bands": narrow, "recall": rec}
        hits += sum(hit)
        preds += len(pred)
        recalls += sum(rec)
        bands_n += len(narrow)
    held["pooled"] = {"hit_rate": hits / preds if preds else None,
                      "hits": hits, "preds": preds,
                      "recall": recalls / bands_n if bands_n else None,
                      "recalls": recalls, "bands": bands_n}
    R["held_out_scoring"] = held

    # Harmonic series: pooled Arm A mode-4 centres
    pooled = []
    for m in MAP_MS:
        for b in A[f"m{m}_mode4"]["bands"]:
            if b["width_u"] <= 0.6:
                pooled.append(b["u_centre"])
    centres, clusters = cluster_centres(pooled)
    k = np.arange(1, len(centres) + 1, dtype=float)
    y = np.sqrt(np.array(centres))
    slope, intercept = np.polyfit(k, y, 1)
    pred_y = slope * k + intercept
    r2 = 1 - np.sum((y - pred_y) ** 2) / np.sum((y - y.mean()) ** 2)
    R["harmonic"] = {"pooled_u": pooled, "clusters": clusters,
                     "centres": centres, "sqrt_fit_slope": float(slope),
                     "sqrt_fit_intercept": float(intercept),
                     "sqrt_fit_r2": float(r2)}

    # Arm C: tail deterministic modes 24/32/40 + jitter vort
    tail_pts = [(m, D, 1.0, mode) for m in [10.0, 20.0]
                for mode in [24, 32, 40]
                for D in [1.4, 1.5, 1.6, 1.7, 1.8]]
    res = growth_cached(cache, tail_pts)
    C = {}
    for (m, D, g, mode), r in zip(tail_pts, res):
        C.setdefault(f"m{m}_mode{mode}", {})[f"D{D}"] = r["ampmax"]
    rng = np.random.default_rng(seed_base + 30000)
    j_pts = [(10.0, 1.8, 1.0), (20.0, 1.8, 1.0), (10.0, 1.5, 1.0)]
    jres = shear3.run_grid(rng, j_pts, trials=8, dt=0.1, chunk=24)
    C["jitter"] = {f"m{m}_D{D}": {
        "vort": float(jres["vort_mean"][j]),
        "per_trial": [float(x) for x in jres["per_trial"][j]]}
        for j, (m, D, g) in enumerate(j_pts)}
    R["arms"]["tail"] = C
    print("C tail done", flush=True)

    # Arm D: drift, global tracker, fresh seed per point
    Dd = {}
    for j, (m, D) in enumerate(DRIFT_PTS):
        rng = np.random.default_rng(seed_base + 40000 + j)
        frames = shear2.run_batch(rng, D, batch=8, m=m, eta=0.0,
                                  T=120.0, dt=0.05,
                                  record_from=40.0, rec_every=0.25)
        vps, vns, vorts = [], [], []
        for b in range(8):
            dets = val.detections(frames[b])
            g = val.global_track(dets, dt_rec=0.25)
            vps.append(g["vx_pos"])
            vns.append(g["vx_neg"])
            vorts.append(float(np.mean([len(d) for d in dets])))
        Dd[f"m{m}_D{D}"] = {
            "vort": float(np.mean(vorts)),
            "vx_pos": float(np.mean(vps)),
            "vx_pos_sd": float(np.std(vps)),
            "vx_neg": float(np.mean(vns)),
            "vx_neg_sd": float(np.std(vns)),
            "per_trial_vx_pos": vps, "per_trial_vx_neg": vns,
            "per_trial_vort": vorts}
        print("D", m, D, round(Dd[f"m{m}_D{D}"]["vx_pos"], 3),
              round(Dd[f"m{m}_D{D}"]["vx_neg"], 3), flush=True)
    R["arms"]["drift"] = Dd

    # Arm E: dt guard, 12 points dt=0.025 vs 0.05
    e_pts = [(5.0, 0.80, 1.0, 4), (5.0, 1.05, 1.0, 4),
             (5.0, 1.75, 1.0, 4), (5.0, 0.50, 1.0, 4),
             (5.0, 1.65, 1.0, 4), (10.0, 0.35, 1.0, 4),
             (10.0, 0.75, 1.0, 4), (10.0, 1.85, 1.0, 4),
             (10.0, 0.60, 1.0, 16), (20.0, 0.55, 1.0, 4),
             (20.0, 1.00, 1.0, 4), (20.0, 1.50, 1.0, 8)]
    r05 = growth_cached(cache, e_pts, dt=0.05)
    r025 = growth_cached(cache, e_pts, dt=0.025)
    E = [{"m": m, "delta": D, "mode": mode,
          "ampmax_dt005": a["ampmax"], "ampmax_dt0025": b["ampmax"]}
         for (m, D, g, mode), a, b in zip(e_pts, r05, r025)]
    R["arms"]["dt_guard"] = E
    print("E dt guard done", flush=True)

    # Frozen claims (prereg_v0.4.0.md)
    def bands(m, mode, arm=A):
        return arm[f"m{m}_mode{mode}"]["bands"]

    def amp_at(m, mode, D, arm=A):
        row = arm[f"m{m}_mode{mode}"]
        return row["ampmax"][DS.index(D)]

    def onset_u(m, arm=A):
        b = bands(m, 4, arm)[0]
        return b["lo"] * np.sqrt(m)

    def band_containing(m, mode, D):
        for b in bands(m, mode):
            if b["lo"] <= D <= b["hi"]:
                return b
        return None

    m10_c = [band_containing(10.0, mode, 1.075) for mode in [4, 8, 16]]
    m20_c = [band_containing(20.0, mode, 1.80) for mode in [4, 8]]
    claims = {
        "E1": (sum((e["ampmax_dt005"] >= 1) == (e["ampmax_dt0025"] >= 1)
                   for e in E) >= 11
               and all(e["ampmax_dt005"] <= 0.1
                       and e["ampmax_dt0025"] <= 0.1 for e in E[:3])),
        "E2": (len(bands(5.0, 4)) < len(bands(10.0, 4))
               < len(bands(20.0, 4))),
        "E3": all(0.85 <= onset_u(m) <= 1.05 for m in MAP_MS),
        "E4": all(0.85 <= onset_u(m, B) <= 1.05 for m in HELD_MS),
        "E5": held["pooled"]["hit_rate"] >= 0.5,
        "E6": held["pooled"]["recall"] >= 0.6,
        "E7": r2 >= 0.95,
        "E8": (amp_at(10.0, 4, 1.8) >= 1.0
               and amp_at(10.0, 8, 1.8) >= 1.0
               and amp_at(10.0, 16, 1.8) <= 0.1
               and all(C[f"m10.0_mode{mode}"]["D1.8"] <= 0.1
                       for mode in [24, 32, 40])
               and amp_at(20.0, 4, 1.8) >= 1.0),
        "E9": (0.15 <= C["jitter"]["m10.0_D1.8"]["vort"] <= 0.9
               and C["jitter"]["m10.0_D1.5"]["vort"] <= 0.5),
        "E10": all(
            d["vx_pos"] > 0.2 and d["vx_neg"] < -0.2
            and abs(d["vx_pos"] + d["vx_neg"])
            <= 0.2 * np.mean([abs(d["vx_pos"]), abs(d["vx_neg"])])
            for d in Dd.values()),
        "E11": (np.mean([abs(Dd["m5.0_D0.75"]["vx_pos"]),
                         abs(Dd["m5.0_D0.75"]["vx_neg"])])
                < 0.7 * min(
                    np.mean([abs(Dd["m5.0_D0.5"]["vx_pos"]),
                             abs(Dd["m5.0_D0.5"]["vx_neg"])]),
                    np.mean([abs(Dd["m5.0_D1.0"]["vx_pos"]),
                             abs(Dd["m5.0_D1.0"]["vx_neg"])]))),
        "E12": (all(b is not None for b in m10_c)
                and max(b["centre"] for b in m10_c)
                - min(b["centre"] for b in m10_c) <= 0.03
                and all(b is not None for b in m20_c)
                and abs(m20_c[0]["centre"] - m20_c[1]["centre"]) <= 0.03),
        "E13": ((bands(10.0, 16)[0]["hi"] - bands(10.0, 16)[0]["lo"])
                > (bands(10.0, 4)[0]["hi"] - bands(10.0, 4)[0]["lo"])
                and all(b["centre"] <= 1.2 for b in bands(10.0, 16))
                and any(b["centre"] > 1.2 for b in bands(10.0, 4))),
    }
    R["claims"] = {k: bool(x) for k, x in claims.items()}
    R["score"] = f"{sum(claims.values())}/{len(claims)}"
    with open(out_path, "w") as f:
        json.dump(R, f, indent=2, sort_keys=True)
        f.write("\n")
    print(R["score"], R["claims"])


if __name__ == "__main__":
    main()
