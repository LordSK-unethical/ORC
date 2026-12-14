"""Unit tests for bonzo_system.strategy (plain runner, no pytest needed)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from strategy import (  # noqa: E402
    StructureTracker, apply_h1_close, arbitration_key, build_tjl2_candidates,
    calculate_volume, dbscan_aoi, engulfing_direction, find_pivots,
    m5_engulfing_qualifies, merge_zones, qml_anchor_candidates, replay_invalidation,
    sl_buffer,
)

TICK = 0.01
FAILURES = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" :: {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


def C(t, o, h, l, c):
    return {"time": t, "o": o, "h": h, "l": l, "c": c}


# --- R3 tie handling: equal within 1 tick -> no pivot ---
cand = [C(0, 100, 101, 99, 100), C(60, 100, 102, 99, 101),
        C(120, 101, 102.00, 100, 101),  # high equal-ish (within tick of prev? diff 0.00)
        C(180, 101, 101, 100, 100)]
hi, _ = find_pivots(cand, 1, 1, TICK)
check("R3 tie excluded from pivots", 1 not in hi, f"hi={hi}")

# --- E9 / U1-U2: bearish trend, then small-body close above protected LH = CHoCH only;
#     large-body close above = both MSS+CHoCH; wick-only = neither ---
def bearish_series(break_candle):
    # Explicit alternating pivots (1L/1R): H102 -> L95 -> H100(LH) -> L94(LL)
    # -> H98(LH, protected) -> L93(LL). Mid candles carry no pivots.
    s = [
        C(0,   100, 100, 99, 100),   # 0 setup
        C(60,  101, 102, 100, 101),  # 1 H1=102 first
        C(120, 100, 101, 97, 99),    # 2 mid
        C(180, 96,  96,  95, 96),    # 3 L1=95 first
        C(240, 99,  99,  96, 98),    # 4 mid
        C(300, 99,  100, 97, 99),    # 5 H2=100 LH
        C(360, 97,  98,  96, 97),    # 6 mid
        C(420, 95,  95,  94, 95),    # 7 L2=94 LL
        C(480, 97,  97,  96, 97),    # 8 mid
        C(540, 96,  98,  95, 97),    # 9 H3=98 LH (protected)
        C(600, 97,  96,  95, 96),    # 10 mid
        C(660, 94,  92,  93, 94),    # 11 L3=93 LL
        C(720, 96,  97,  96, 96),    # 12 mid (confirms L3)
    ]
    s.append(break_candle)
    return s

def run_tracker(series, L=1, R=1):
    tr = StructureTracker(L, R, TICK, "TEST")
    all_ev = []
    for c in series:
        all_ev.extend(tr.feed(c))
    return tr, all_ev

# protected LH = 98 (idx9). Break candle at t=780.
small = bearish_series(C(780, 98.5, 99.0, 98.3, 98.7))   # close>98, body 0.2/0.7=28% -> CHoCH only
_, ev = run_tracker(small)
types_small = {(e["type"], e["direction"]) for e in ev if e["candle_time"] == 780}
check("U2 small-body close = CHoCH only", ("CHoCH", "BUY") in types_small and ("MSS", "BUY") not in types_small, str(types_small))

large = bearish_series(C(780, 98.2, 101.0, 98.0, 100.8))  # body 2.6/3.0=87% -> both
_, ev = run_tracker(large)
types_large = {(e["type"], e["direction"]) for e in ev if e["candle_time"] == 780}
check("U1+U2 large-body close = both MSS and CHoCH", ("CHoCH", "BUY") in types_large and ("MSS", "BUY") in types_large, str(types_large))

wick = bearish_series(C(780, 97.5, 102.0, 97.2, 97.8))    # wick above 98, close below -> neither
_, ev = run_tracker(wick)
types_wick = {(e["type"], e["direction"]) for e in ev if e["candle_time"] == 780}
check("wick-only penetration = neither MSS nor CHoCH", len(types_wick) == 0, str(types_wick))

# --- TJL2 geometry + D02 activation + predecessor ---
h1 = [
    C(0,     100, 101, 99,  100),   # 0 setup
    C(3600,  108, 110, 100, 108),   # 1 H=110 first swing high
    C(7200,  102, 104, 97,  100),   # 2 mid
    C(10800, 96,  96,  95,  96),    # 3 L=95 first swing low
    C(14400, 102, 103, 99,  102),   # 4 mid (low 99 > HL 98)
    C(18000, 103, 104, 98,  100),   # 5 HL=98 (98>95); body bottom min(103,100)=100 -> zone [98,100]
    C(21600, 100, 106, 100, 105),   # 6 mid (low 100 > 98)
    C(25200, 105, 112, 104, 111),   # 7 HH=112 > 110 activates; avail = 25200+3600
    C(28800, 111, 111, 108, 109),   # 8 right neighbour
]
zones, _, _ = build_tjl2_candidates(h1, TICK)
bull = [z for z in zones if z["direction"] == "BUY"]
check("TJL2 bullish zone geometry [wicklow,bodybottom]=[98,100]",
      bull and abs(bull[0]["zone_low"] - 98) < 1e-9 and abs(bull[0]["zone_high"] - 100) < 1e-9, str(bull))
check("D02 activation after HH + availability +1h",
      bull and bull[0]["activated"] and bull[0]["available_from"] == 25200 + 3600, str(bull))
check("U4 predecessor = preceding swing high 110",
      bull and bull[0]["predecessor_tjl1"] == 110, str(bull))

# --- U8-A/B: extension once, live+interacted; invalidation on close only ---
z = dict(bull[0])
ev1 = apply_h1_close(z, C(28800, 99, 100, 97.0, 99.5), interacted=True)   # wick below 98, close back above
check("D03 sweep during interaction extends (eff_low=98-1.5*2=95)", ev1 == "EXTENDED" and abs(z["eff_low"] - 95) < 1e-9, str(z))
ev2 = apply_h1_close(z, C(32400, 96, 99, 94.0, 97.0), interacted=True)    # second sweep attempt
check("U8-C no second extension", ev2 is None and abs(z["eff_low"] - 95) < 1e-9, str(z))
ev3 = apply_h1_close(z, C(36000, 96, 97, 93.0, 94.5), interacted=False)    # close below eff_low 95
check("U8-A close beyond effective boundary invalidates", ev3 == "INVALIDATED" and z["invalidated"], str(z))
z2 = dict(bull[0]); z2["extended"] = False; z2["eff_low"] = 98
ev4 = apply_h1_close(z2, C(28800, 99, 100, 97.0, 97.5), interacted=True)  # wick+close below orig 98, above hyp 95
check("close below original starts multi-candle sweep (not yet invalidated)", ev4 == "SWEEPING" and z2["sweep_extreme"] == 97.0, str(z2))
ev5 = apply_h1_close(z2, C(32400, 97.5, 98, 94.8, 94.9), interacted=True)  # wick beyond hyp 95
check("sweep beyond permitted 2.5x boundary = EXCESSIVE (never clamped)", ev5 == "EXCESSIVE" and z2["sweep_state"] == "EXCESSIVE" and z2["sweep_extreme"] == 94.8, str(z2))

# --- U3 buffer ---
check("U3 buffer max(2*spread, .1*ATR)", abs(sl_buffer(0.20, 8.0) - 0.80) < 1e-9 and abs(sl_buffer(0.50, 8.0) - 1.0) < 1e-9)

# --- M5 engulfing overlap (skill rule: >=50% of zone span) ---
zone = {"zone_low": 100.0, "zone_high": 104.0, "eff_low": 100.0, "eff_high": 104.0,
        "direction": "BUY", "extended": False}
prev = C(0, 103, 103.5, 100.5, 101)
cur_ok = C(300, 100.8, 104.5, 100.2, 104.2)   # bullish engulfing, body overlap [100.8,104]=3.2/4=80%
cur_weak = C(300, 102.8, 104.5, 102.2, 104.2) # engulfs? prev body [101,103]; cur body [102.8,104.2] does not cover low -> not engulfing
check("engulfing direction", engulfing_direction(prev, cur_ok) == "BUY")
q, ov = m5_engulfing_qualifies(cur_ok, zone)
check("engulfing >=50% of zone qualifies", q and ov["original"]["pct_of_zone"] >= 50.0, str(ov))

# --- U6 merging: cross-family never; same-family positive overlap merges ---
za = {"zone_id": "TJL2-BULLISH@1", "family": "TJL2", "direction": "BUY", "eff_low": 100, "eff_high": 104,
      "activated": True, "invalidated": False, "available_from": 10, "predecessor_tjl1": 120}
zb = {"zone_id": "TJL2-BULLISH@2", "family": "TJL2", "direction": "BUY", "eff_low": 103, "eff_high": 107,
      "activated": True, "invalidated": False, "available_from": 20, "predecessor_tjl1": 120}
zc = {"zone_id": "QML@3", "family": "QML", "direction": "BUY", "eff_low": 102, "eff_high": 106,
      "activated": True, "invalidated": False, "available_from": 15, "predecessor_tjl1": 120}
merged = merge_zones([za, zb, zc])
check("U6 same-family merge, QML excluded", len(merged) == 1 and set(merged[0]["component_ids"]) == {za["zone_id"], zb["zone_id"]}
      and merged[0]["available_from"] == 20 and merged[0]["executable"], str(merged))

# --- QML candidates non-executable (R1) ---
qc = qml_anchor_candidates(h1, TICK)
check("R1 QML candidates all non-executable, no geometry", qc and all(not c["executable"] and c["geometry"] is None for c in qc))

# --- AOI DBSCAN ---
pts = [{"price": 100.0, "time": 1}, {"price": 100.05, "time": 2}, {"price": 100.1, "time": 3},
       {"price": 200.0, "time": 4}]
clusters, noise = dbscan_aoi(pts, atr_value=10.0, epsilon=0.50, min_samples=2)
check("U7 AOI cluster + noise retained", len(clusters) == 1 and len(noise) == 1, f"{clusters} {noise}")

# --- volume calc ---
v, why = calculate_volume(risk_money=8.85, sl_distance=10.0, tick_size=0.01, tick_value=1.0,
                          vol_min=0.01, vol_max=20.0, vol_step=0.01, max_volume_cap=0.10)
check("volume from risk (8.85/(10/0.01*1)=0.00885 -> below min -> skip)", v is None and why == "BROKER_MIN_VOLUME_EXCEEDS_RISK_BUDGET", f"{v} {why}")
v2, _ = calculate_volume(risk_money=88.5, sl_distance=10.0, tick_size=0.01, tick_value=1.0,
                         vol_min=0.01, vol_max=20.0, vol_step=0.01, max_volume_cap=0.10)
check("volume capped at config max", v2 == 0.08, str(v2))  # floor(88.5/1000/0.01)=0.08

# --- arbitration key U8-E ---
k1 = arbitration_key(100, 100, 50, 10, "Z-A")
k2 = arbitration_key(100, 100, 60, 10, "Z-A")
k3 = arbitration_key(100, 100, 50, 10, "Z-B")
check("U8-E ordering", (k1 < k2) and (k1 < k3))

# --- Auditor defect 4/7: unclassified recording + MSS per-pivot dedupe ---
# MIXED context (no established trend): small-body close above latest high -> UNCLASSIFIED only
mixed_series = [
    C(0, 100, 100, 99, 100), C(60, 101, 102, 100, 101), C(120, 100, 101, 97, 99),
    C(180, 96, 96, 95, 96), C(240, 99, 99, 96, 98),
    C(300, 98.5, 102.5, 98.3, 102.2),   # close above swing high 102, body 3.7/4.2=88% -> MSS (deduped)
    C(360, 102.2, 103.0, 102.0, 102.8), # again beyond same pivot -> no second MSS
]
_, ev_mixed = run_tracker(mixed_series)
mss_count = sum(1 for e in ev_mixed if e["type"] == "MSS")
check("MSS deduped per broken pivot", mss_count == 1, str(ev_mixed))

# Bearish-trend series ending with small-body close above protected LH but trend cannot
# be established differently: use tracker directly on bearish_series with a tiny-body
# break while trend is BEARISH -> CHoCH (already covered); here verify UNCLASSIFIED when
# close beyond latest pivot with <50% body in MIXED context.
mixed2 = [
    C(0, 100, 100, 99, 100), C(60, 101, 102, 100, 101), C(120, 100, 101, 97, 99),
    C(180, 96, 96, 95, 96), C(240, 99, 99, 96, 98),
    C(300, 101.5, 102.4, 101.2, 102.1),  # close>102, body 0.6/1.2=50%? use 102.05 body .55/1.2=45% -> unclassified
]
_, ev_u = run_tracker(mixed2)
check("U2 unclassified break recorded (MIXED, small body)",
      any(e["type"] == "UNCLASSIFIED_BREAK" for e in ev_u), str(ev_u))

# --- Auditor defect 1: historical invalidation replay ---
zones_r, _, _ = build_tjl2_candidates(h1, TICK)
z_replay = dict(next(z for z in zones_r if z["direction"] == "BUY"))
h1_close_through = h1 + [C(32400, 99, 100, 90.0, 97.0)]  # close 97 < zone_low 98 after availability 28800
n_inv = replay_invalidation([z_replay], h1_close_through)
check("U8-A replay_invalidation marks historically closed-through zone", n_inv == 1 and z_replay["invalidated"], str(z_replay))
z_ok = dict(next(z for z in zones_r if z["direction"] == "BUY"))
n_ok = replay_invalidation([z_ok], h1)
check("replay leaves intact zone valid", n_ok == 0 and not z_ok["invalidated"], str(z_ok))

print()
if FAILURES:
    print(f"{len(FAILURES)} FAILURE(S): {FAILURES}")
    sys.exit(1)
print("ALL TESTS PASSED")
