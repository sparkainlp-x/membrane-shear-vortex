# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Scored run v0.5.0. Usage: run_v050.py [seed_base] [out_json]

Frozen design/claims: prereg_v0.5.0.md. Deterministic growth
arms via C scanner shear5_scan.c (compiled to /tmp; protocol
identical to shear5.growth_scan_ly, equivalence tested),
cached exact in /tmp/shear_v050_cache.json keyed
(m,Delta,gamma,mode,ly) so interrupted runs resume and pilot
points reproduce exactly. Stochastic Arm H: fresh seed from
seed_base. dt guard Arm G in Python (shear5, dt=0.025).
"""

import json
import math
import os
import subprocess
import sys

import numpy as np

import shear3
import shear5

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = "/tmp/shear_v050_cache.json"
EXE = "/tmp/shear5_scan"
HW = 0.25
U_GRID = [round(0.7 + 0.1 * i, 2) for i in range(82)]  # ..8.8
MAP_MS = [6, 7, 8, 9, 12]
PRED = {"m11_mode4": "1110101100", "m14_mode4": "1111101000",
        "m11_mode8": "1110101100"}


def key(m, D, g, mode, ly):
    return f"{float(m)}|{D:.6f}|{float(g)}|{mode}|{ly}"


def load_cache():
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH) as f:
            return json.load(f)
    return {}


def ensure_exe():
    subprocess.run(
        ["gcc", "-O3", "-march=native", "-fno-math-errno",
         "-fopenmp", "-o", EXE,
         os.path.join(HERE, "shear5_scan.c"), "-lm"],
        check=True, capture_output=True)


def growth_cached(cache, points):
    """points: list of (m, delta, gamma, mode, ly)."""
    missing = [p for p in points if key(*p) not in cache]
    if missing:
        ensure_exe()
        inp = "\n".join(f"{m} {D:.17g} {g} {mode} {ly}"
                        for m, D, g, mode, ly in missing)
        out = subprocess.run(
            [EXE], input=inp, capture_output=True, text=True,
            check=True, env=dict(os.environ, OMP_NUM_THREADS="4"))
        for line in out.stdout.strip().splitlines():
            m, D, g, mode, ly, amp, tc = line.split()
            cache[key(float(m), float(D), float(g), int(mode),
                      int(ly))] = {
                "ampmax": float(amp),
                "t_cross": None if float(tc) < 0 else float(tc)}
        with open(CACHE_PATH, "w") as f:
            json.dump(cache, f)
    return [cache[key(*p)] for p in points]


def row_points(m, mode, gamma=1.0, ly=24, us=None, cap=2.8):
    us = U_GRID if us is None else us
    pts, keep_us = [], []
    for u in us:
        D = u / math.sqrt(m)
        if D <= cap:
            pts.append((float(m), D, float(gamma), mode, ly))
            keep_us.append(u)
    return keep_us, pts


def make_row(cache, m, mode, gamma=1.0, ly=24, us=None):
    keep_us, pts = row_points(m, mode, gamma, ly, us)
    res = growth_cached(cache, pts)
    amps = [r["ampmax"] for r in res]
    ex = shear5.existence(keep_us, amps, half_window=HW)
    ex18 = shear5.existence(keep_us, amps, half_window=0.18)
    ex35 = shear5.existence(keep_us, amps, half_window=0.35)
    grow_u = [u for u, a in zip(keep_us, amps) if a >= 1.0]
    extra = [u for u in grow_u
             if all(abs(u - c) > HW for c in shear5.U_CENTRES)]
    return {
        "m": m, "mode": mode, "gamma": gamma, "ly": ly,
        "us": keep_us,
        "ds": [p[1] for p in pts],
        "ampmax": amps,
        "t_cross": [r["t_cross"] for r in res],
        "existence": "".join("1" if e else "0" for e, _ in ex),
        "existence_hw018": "".join("1" if e else "0"
                                   for e, _ in ex18),
        "existence_hw035": "".join("1" if e else "0"
                                   for e, _ in ex35),
        "window_max_amp": [mx for _, mx in ex],
        "count": sum(1 for e, _ in ex if e),
        "grow_u": grow_u,
        "extra_band_u": extra,
        "first_grow_u": grow_u[0] if grow_u else None,
    }


def count_subset(row, kmax=7):
    """Existence count over centres k<=kmax from a row dict."""
    return sum(1 for c in row["existence"][:kmax + 1] if c == "1")


def main():
    seed_base = int(sys.argv[1]) if len(sys.argv) > 1 else 1101
    out_json = sys.argv[2] if len(sys.argv) > 2 \
        else "results_v0.5.0.json"
    cache = load_cache()
    arms = {}

    # A+B existence map
    arms["map"] = {}
    for m in MAP_MS:
        for mode in (4, 8):
            arms["map"][f"m{m}_mode{mode}"] = make_row(
                cache, m, mode)
    # C gamma at m=8 mode 4, u<=6.8
    us68 = [u for u in U_GRID if u <= 6.8]
    arms["gamma"] = {}
    for g in (0.5, 0.75, 1.25, 1.5):
        arms["gamma"][f"g{g}"] = make_row(cache, 8, 4, gamma=g,
                                          us=us68)
    # D strip width m=8 mode 4
    arms["ly"] = {}
    for ly in (16, 32):
        arms["ly"][f"ly{ly}"] = make_row(cache, 8, 4, ly=ly,
                                         us=us68)
    # E modes, u step 0.2
    us02 = [round(0.7 + 0.2 * i, 2) for i in range(41)]
    arms["modes"] = {}
    for m, mode in [(8, 3), (8, 6), (8, 12), (12, 3)]:
        arms["modes"][f"m{m}_mode{mode}"] = make_row(
            cache, m, mode, us=us02)
    # F held-out m
    arms["held_out"] = {}
    for m, mode in [(11, 4), (14, 4), (11, 8)]:
        arms["held_out"][f"m{m}_mode{mode}"] = make_row(
            cache, m, mode)

    # G dt guard (Python, dt=0.025 vs cached dt=0.05)
    guard_pts = [(7, 6.5 / math.sqrt(7), 4), (7, 3.0 / math.sqrt(7), 4),
                 (8, 0.5, 4), (8, 1.0, 4),
                 (12, 5.9 / math.sqrt(12), 4),
                 (6, 4.0 / math.sqrt(6), 4)]
    guard = []
    for m, D, mode in guard_pts:
        ref = growth_cached(cache, [(float(m), D, 1.0, mode, 24)])[0]
        fine = shear5.growth_scan_ly(
            [(float(m), D, 1.0, mode)], ly=24, dt=0.025)[0]
        guard.append({"m": m, "delta": D, "mode": mode,
                      "ampmax_dt005": ref["ampmax"],
                      "ampmax_dt0025": fine["ampmax"],
                      "agree": bool((ref["ampmax"] >= 1)
                                    == (fine["ampmax"] >= 1))})
    arms["dt_guard"] = guard

    # H jitter link, fresh seed
    rng = np.random.default_rng(seed_base)
    jit = shear3.run_grid(rng, [(8.0, 0.5, 1.0), (8.0, 1.0, 1.0)],
                          trials=8, T=120.0, dt=0.1)
    arms["jitter"] = {
        "m": 8.0, "ds": [0.5, 1.0],
        "vort_mean": [float(x) for x in jit["vort_mean"]],
        "vort_sd": [float(x) for x in jit["vort_sd"]],
        "per_trial": [[float(x) for x in row]
                      for row in jit["per_trial"]],
    }

    mp = arms["map"]
    cnt = {m: mp[f"m{m}_mode4"]["count"] for m in MAP_MS}
    agree48 = sum(1 for m in MAP_MS
                  for a, b in zip(mp[f"m{m}_mode4"]["existence"],
                                  mp[f"m{m}_mode8"]["existence"])
                  if a == b)
    base8 = mp["m8_mode4"]  # gamma=1, ly=24 reference row
    gcount = {g: count_subset(arms["gamma"][f"g{g}"])
              for g in (0.5, 0.75, 1.25, 1.5)}
    gcount[1.0] = count_subset(base8)
    ly_first = {24: base8["first_grow_u"],
                16: arms["ly"]["ly16"]["first_grow_u"],
                32: arms["ly"]["ly32"]["first_grow_u"]}
    ly_diff = {}
    for ly in (16, 32):
        pat = arms["ly"][f"ly{ly}"]["existence"][:8]
        ref = base8["existence"][:8]
        ly_diff[ly] = sum(1 for a, b in zip(pat, ref) if a != b)
    mode_agree = {}
    for name, row in arms["modes"].items():
        ref = mp[f"m{row['m']}_mode4"]["existence"]
        mode_agree[name] = sum(1 for a, b in zip(row["existence"],
                                                 ref) if a == b)
    held_score = {}
    for name, pred in PRED.items():
        obs = arms["held_out"][name]["existence"]
        held_score[name] = sum(1 for a, b in zip(pred, obs)
                               if a == b)

    claims = {
        "F1": all(g["agree"] for g in guard),
        "F2": bool(cnt[7] >= cnt[8] + 3 and cnt[12] > cnt[8]),
        "F3": bool((cnt[7] + cnt[9]) / 2
                   - (cnt[6] + cnt[8] + cnt[12]) / 3 >= 2),
        "F4": bool(agree48 >= 45),
        "F5": bool(all(mp[f"m{m}_mode{mode}"]["existence"][0] == "1"
                       for m in MAP_MS for mode in (4, 8))
                   and all(mp[f"m{m}_mode{mode}"]["existence"][k] == "0"
                           for m in MAP_MS if m < 9
                           for mode in (4, 8) for k in (8, 9))),
        "F6": bool(gcount[0.75] > gcount[1.0]
                   and gcount[1.5] < gcount[1.0]
                   and gcount[0.5] <= gcount[0.75]),
        "F7": bool(ly_first[32] <= ly_first[24] <= ly_first[16]
                   and max(ly_diff.values()) >= 2),
        "F8": bool(all(v >= 6 for v in mode_agree.values())),
        "F9": bool(held_score["m11_mode4"] >= 6),
        "F10": bool(held_score["m14_mode4"] >= 6),
        "F11": bool(arms["jitter"]["vort_mean"][0]
                    > arms["jitter"]["vort_mean"][1] + 0.5),
        "F12": bool(sum(len(mp[f"m{m}_mode4"]["extra_band_u"])
                        for m in MAP_MS) >= 5),
    }
    summary = {
        "mode4_counts": cnt,
        "mode8_counts": {m: mp[f"m{m}_mode8"]["count"]
                         for m in MAP_MS},
        "agree_mode4_mode8_cells": agree48,
        "gamma_counts_k_le_7": {str(g): c
                                for g, c in gcount.items()},
        "ly_first_grow_u": {str(k): v for k, v in ly_first.items()},
        "ly_pattern_diff_cells": {str(k): v
                                  for k, v in ly_diff.items()},
        "mode_agree_cells": mode_agree,
        "held_out_predictions": PRED,
        "held_out_scores": held_score,
        "extra_band_points_mode4": sum(
            len(mp[f"m{m}_mode4"]["extra_band_u"]) for m in MAP_MS),
    }
    score = f"{sum(claims.values())}/{len(claims)}"
    out = {"seed_base": seed_base, "score": score,
           "claims": claims, "summary": summary, "arms": arms,
           "u_centres": shear5.U_CENTRES, "half_window": HW}
    with open(out_json, "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print("score", score)
    print(json.dumps(claims, indent=1))
    print(json.dumps(summary, indent=1))
    for sect in ("map", "gamma", "ly", "modes", "held_out"):
        for name, row in arms[sect].items():
            print(sect, name, row["existence"], "count",
                  row["count"], "grow_u", row["grow_u"])
    print("jitter", arms["jitter"]["vort_mean"])
    print("dt_guard", [(g["m"], round(g["delta"], 3),
                        round(g["ampmax_dt005"], 3),
                        round(g["ampmax_dt0025"], 3), g["agree"])
                       for g in guard])


if __name__ == "__main__":
    main()
