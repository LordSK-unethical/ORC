"""AOI tradable-family tests (U10 amendment)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from strategy import build_aoi_zones, sweep_sl_for_zone  # noqa: E402

FAILURES = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" :: {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


def C(t, o, h, l, c):
    return {"time": t, "o": o, "h": h, "l": l, "c": c}


# M5 series with repeated swing-low pivots near 100 and swing-high pivots near 120
m5 = [C(0, 110, 111, 109, 110), C(300, 110, 112, 108, 110)]  # lead-in mids
t = 600
for k in range(4):
    m5.append(C(t, 110, 115, 100.0 + 0.1 * k, 112)); t += 300            # swing-low pivot ~100.x
    m5.append(C(t, 112, 116, 105, 114)); t += 300                        # mid
    m5.append(C(t, 114, 120.0 + 0.1 * k, 113, 119)); t += 300            # swing-high pivot ~120.x
    m5.append(C(t, 119, 121 if k == 3 else 116, 118, 119)); t += 300     # mid (last high 121 avoids final pivot break)
m5.append(C(t, 119, 118, 117, 118)); t += 300
m5.append(C(t, 118, 117, 116, 117))
h1 = [
    C(0, 108, 112, 107, 111), C(1800, 100, 105, 85.0, 95), C(3600, 111, 130, 110, 128),
    C(7200, 128, 129, 90.0, 95), C(10800, 95, 100, 94, 99),
]
zones, clusters, noise = build_aoi_zones(m5, h1, 0.01, available_from=20000, atr_value=5.0, ref_price=110.0)
check("AOI zones built from clusters", len(zones) >= 1, str(zones))
buys = [z for z in zones if z["direction"] == "BUY"]
sells = [z for z in zones if z["direction"] == "SELL"]
check("swing-low cluster -> BUY zone near 100", any(z["zone_low"] <= 100.0 <= z["zone_high"] for z in buys), str(zones))
check("swing-high cluster -> SELL zone near 120", any(z["zone_low"] <= 120.0 <= z["zone_high"] for z in sells), str(zones))
check("AOI zones family/activation fields", all(z["family"] == "AOI" and z["activated"]
      and z["available_from"] == 20000 and z["sweep_state"] == "NONE" for z in zones), str(zones))
check("AOI predecessor present (H1 preceding swing)", all(z["predecessor_tjl1"] is not None for z in zones), str(zones))

zones_strict, _c, _n = build_aoi_zones(m5, h1, 0.01, available_from=20000, atr_value=5.0,
                                       min_points=6, purity=1.0, ref_price=110.0)
check("tightened params (min6/purity1.0) exclude 4-point clusters", len(zones_strict) == 0, str(zones_strict))
zones_v2, _c2, _n2 = build_aoi_zones(m5, h1, 0.01, available_from=20000, atr_value=5.0,
                                    min_points=4, purity=0.75, ref_price=110.0)
check("V2 params (min4/purity0.75) keep unanimous 4-point clusters", len(zones_v2) >= 1, str(zones_v2))

# Location-based direction (owner correction): same clusters, ref below both -> both SELL;
# ref above both -> both BUY; ref inside a cluster -> that cluster skipped.
z_above, _c3, _n3 = build_aoi_zones(m5, h1, 0.01, available_from=20000, atr_value=5.0, ref_price=90.0)
check("clusters overhead price are SELL", z_above and all(z["direction"] == "SELL" for z in z_above), str(z_above))
z_below, _c4, _n4 = build_aoi_zones(m5, h1, 0.01, available_from=20000, atr_value=5.0, ref_price=130.0)
check("clusters underneath price are BUY", z_below and all(z["direction"] == "BUY" for z in z_below), str(z_below))
z_inside, _c5, _n5 = build_aoi_zones(m5, h1, 0.01, available_from=20000, atr_value=5.0, ref_price=100.1)
check("cluster containing ref price skipped (undefined side)",
      all(not (z["zone_low"] <= 100.1 <= z["zone_high"]) for z in z_inside), str(z_inside))

if buys:
    z = buys[0]
    sl, basis, reason = sweep_sl_for_zone(z, 0.8, 0.01)
    check("AOI SL beyond distal (lower) edge - buffer, zone-boundary basis",
          basis == "ZONE_BOUNDARY" and abs(sl - (z["zone_low"] - 0.8)) < 0.011, str((sl, basis, z)))

zones_pad, _c6, _n6 = build_aoi_zones(m5, h1, 0.01, available_from=20000, atr_value=5.0,
                                     ref_price=110.0, pad_atr_mult=0.5)
pad_ok = all(abs((z["zone_high"] - z["zone_low"]) - ((z["raw_high"] - z["raw_low"]) + 2 * 0.5 * 5.0)) < 1e-6
             for z in zones_pad)
check("AOI pad widens span by 2*mult*ATR, raw preserved", pad_ok and len(zones_pad) >= 1, str(zones_pad))

print()
if FAILURES:
    print(f"{len(FAILURES)} FAILURE(S): {FAILURES}")
    sys.exit(1)
print("ALL AOI TESTS PASSED")
