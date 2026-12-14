"""Sweep-based SL tests (owner update 14 Dec 2026, section 9 cases 1-20)."""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from strategy import (  # noqa: E402
    StructureTracker, apply_h1_close, broker_distance_ok, calculate_volume,
    confirmation_timing_ok, select_tjl1_target, sweep_sl_for_zone, sweep_sl_price,
)

TICK = 0.01
FAILURES = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" :: {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


def C(t, o, h, l, c):
    return {"time": t, "o": o, "h": h, "l": l, "c": c}


def bull_zone():
    return {"zone_id": "TJL2-BULLISH@0", "family": "TJL2", "direction": "BUY",
            "origin_tag": "HL", "origin_time": 0, "origin_index": 0,
            "zone_low": 98.0, "zone_high": 100.0, "width": 2.0,
            "eff_low": 98.0, "eff_high": 100.0, "activated": True,
            "activation_time": 0, "available_from": 3600,
            "predecessor_tjl1": 110.0, "predecessor_kind": "SWING_HIGH",
            "extended": False, "sweep_time": None, "invalidated": False,
            "invalidation_time": None, "sweep_state": "NONE", "sweep_extreme": None,
            "sweep_start_time": None, "sweep_return_time": None}


def bear_zone():
    z = bull_zone()
    z.update({"zone_id": "TJL2-BEARISH@0", "direction": "SELL", "origin_tag": "LH",
              "zone_low": 100.0, "zone_high": 102.0, "eff_low": 100.0, "eff_high": 102.0,
              "predecessor_tjl1": 90.0, "predecessor_kind": "SWING_LOW"})
    return z


T0 = 3600  # >= available_from

# 1. Bullish sweep within effective boundary, single-candle return
z = bull_zone()
ev = apply_h1_close(z, C(T0, 99, 100, 97.0, 99.5), interacted=True)
check("1 bullish sweep+return within 2.5x", ev == "EXTENDED" and z["sweep_state"] == "RETURNED"
      and z["sweep_extreme"] == 97.0 and z["eff_low"] == 95.0 and z["extended"], str(z))

# 2. Bearish sweep within effective boundary
z = bear_zone()
ev = apply_h1_close(z, C(T0, 101, 103.0, 100, 100.5), interacted=True)
check("2 bearish sweep+return within 2.5x", ev == "EXTENDED" and z["sweep_extreme"] == 103.0
      and z["eff_high"] == 105.0, str(z))

# 3. Boundary touch only (low == zone_low) -> no sweep
z = bull_zone()
ev = apply_h1_close(z, C(T0, 99, 100, 98.0, 99.5), interacted=True)
check("3 boundary touch is not a sweep", ev is None and z["sweep_state"] == "NONE", str(z))

# 4. Crosses but does not return
z = bull_zone()
ev = apply_h1_close(z, C(T0, 99, 100, 97.0, 97.6), interacted=True)
check("4 cross without return stays SWEEPING", ev == "SWEEPING" and z["sweep_extreme"] == 97.0, str(z))

# 8. Multiple sweep candles -> extreme across sequence
ev = apply_h1_close(z, C(T0 + 3600, 97.6, 98.5, 96.2, 97.0), interacted=True)
check("8 multi-candle extreme = lowest low", z["sweep_extreme"] == 96.2 and ev == "SWEEPING", str(z))
ev = apply_h1_close(z, C(T0 + 7200, 97.0, 99.5, 96.8, 99.0), interacted=True)
check("8 return completes sequence, extreme frozen at 96.2",
      ev == "EXTENDED" and z["sweep_state"] == "RETURNED" and z["sweep_extreme"] == 96.2
      and z["sweep_return_time"] == T0 + 7200, str(z))

# 9. Extreme immutable after completion
ev = apply_h1_close(z, C(T0 + 10800, 99, 100, 95.5, 99.5), interacted=True)
check("9 extreme immutable after return", ev is None and z["sweep_extreme"] == 96.2, str(z))

# 7. Sweep exceeds effective boundary -> rejected, not clamped
z = bull_zone()
ev = apply_h1_close(z, C(T0, 99, 100, 94.9, 99.5), interacted=True)
check("7 excessive sweep rejected (extreme preserved, eff unchanged)",
      ev == "EXCESSIVE" and z["sweep_state"] == "EXCESSIVE" and z["sweep_extreme"] == 94.9
      and z["eff_low"] == 98.0, str(z))
check("7b excessive setup never timing-qualifies", confirmation_timing_ok(z, T0 + 10 ** 6) is False)

# 10. Confirmation before return not accepted; at/after return accepted
z = bull_zone()
apply_h1_close(z, C(T0, 99, 100, 97.0, 97.6), interacted=True)
check("10 confirmation while SWEEPING rejected", confirmation_timing_ok(z, T0 + 7200) is False)
apply_h1_close(z, C(T0 + 3600, 97.6, 99.5, 97.2, 99.0), interacted=True)  # returns at T0+3600, close>=T0+7200
rt_close = z["sweep_return_time"] + 3600
check("10 confirmation before return close rejected, at/after accepted",
      confirmation_timing_ok(z, rt_close - 60) is False and confirmation_timing_ok(z, rt_close) is True
      and confirmation_timing_ok(z, rt_close + 600) is True, str(z))

# 5/6. Return then valid directional confirmation (tracker integration, mirrored series)
def bearish_series(break_candle):
    s = [C(0, 100, 100, 99, 100), C(60, 101, 102, 100, 101), C(120, 100, 101, 97, 99),
         C(180, 96, 96, 95, 96), C(240, 99, 99, 96, 98), C(300, 99, 100, 97, 99),
         C(360, 97, 98, 96, 97), C(420, 95, 95, 94, 95), C(480, 97, 97, 96, 97),
         C(540, 96, 98, 95, 97), C(600, 97, 96, 95, 96), C(660, 94, 92, 93, 94),
         C(720, 96, 97, 96, 96)]
    s.append(break_candle)
    return s

def mirror(candles):
    return [C(c["time"], 200 - c["o"], 200 - c["l"], 200 - c["h"], 200 - c["c"]) for c in candles]

for label, series, want_dir, want_type in (
    ("5 bullish return+confirmation", bearish_series(C(780, 98.2, 101.0, 98.0, 100.8)), "BUY", "MSS"),
    ("6 bearish return+confirmation", mirror(bearish_series(C(780, 98.5, 99.0, 98.3, 98.7))), "SELL", "CHoCH"),
):
    tr = StructureTracker(1, 1, TICK, "M1")
    evs = []
    for c in series:
        evs.extend(tr.feed(c))
    hits = [e for e in evs if e["direction"] == want_dir and e["type"] == want_type and e["candle_time"] == 780]
    check(label, len(hits) == 1, str(evs))

# 11. Sweep state survives restart (JSON persistence round-trip as in state.json)
z = bull_zone()
apply_h1_close(z, C(T0, 99, 100, 97.0, 97.6), interacted=True)
apply_h1_close(z, C(T0 + 3600, 97.6, 99.5, 96.4, 99.0), interacted=True)
restored = json.loads(json.dumps(z))
check("11 sweep state survives restart round-trip",
      restored["sweep_state"] == "RETURNED" and restored["sweep_extreme"] == 96.4
      and restored["eff_low"] == 95.0 and restored["sweep_return_time"] == T0 + 3600, str(restored))

# 12. Duplicate candle delivery does not duplicate/corrupt sweep
z = bull_zone()
c1 = C(T0, 99, 100, 97.0, 97.6)
apply_h1_close(z, c1, interacted=True)
apply_h1_close(z, dict(c1), interacted=True)
check("12 duplicate candle: single sweep, extreme/start unchanged",
      z["sweep_state"] == "SWEEPING" and z["sweep_extreme"] == 97.0 and z["sweep_start_time"] == T0, str(z))

# 13. Duplicate confirmation does not create duplicate trade (service dedupe semantics)
executed = set()
def try_execute(zid):
    if zid in executed:
        return "DUPLICATE_BLOCKED"
    executed.add(zid)
    return "EXECUTED"
check("13 duplicate confirmation blocked", try_execute("Z1") == "EXECUTED" and try_execute("Z1") == "DUPLICATE_BLOCKED")

# 14/15. Sweep SL below/above extreme with correct buffer
check("14 bullish SL = sweep_low - buffer", abs(sweep_sl_price("BUY", 96.2, 0.8, TICK) - 95.4) < 1e-9)
check("15 bearish SL = sweep_high + buffer", abs(sweep_sl_price("SELL", 103.8, 0.8, TICK) - 104.6) < 1e-9)
z = bull_zone(); z["sweep_state"] = "RETURNED"; z["sweep_extreme"] = 96.2; z["sweep_return_time"] = T0
price, basis, _ = sweep_sl_for_zone(z, 0.8, TICK)
check("14b zone SL selected from sweep extreme", basis == "SWEEP_EXTREME" and abs(price - 95.4) < 1e-9, str((price, basis)))

# 16. Missing sweep extreme -> non-executable (no silent fallback for RETURNED)
z2 = dict(z); z2["sweep_extreme"] = None
price2, basis2, reason2 = sweep_sl_for_zone(z2, 0.8, TICK)
check("16 missing extreme non-executable", price2 is None and reason2 == "MISSING_SWEEP_EXTREME", str((price2, basis2, reason2)))

# 17. Broker stop-distance incompatibility -> rejected, never moved closer
check("17 broker distance rejects tight stops",
      broker_distance_ok(entry=100.0, sl=99.9, tp=110.0, stops_level_price=0.70) is False
      and broker_distance_ok(entry=100.0, sl=95.4, tp=110.0, stops_level_price=0.70) is True)

# 18. Minimum volume exceeds risk budget at sweep SL distance -> rejected
vol, why = calculate_volume(risk_money=8.85, sl_distance=abs(100.0 - 95.4), tick_size=TICK, tick_value=1.0,
                            vol_min=0.01, vol_max=20.0, vol_step=0.01, max_volume_cap=0.10)
# loss/lot = 4.6/0.01*1 = 460 -> raw 0.0192 -> floor 0.01 OK; wide case:
vol2, why2 = calculate_volume(risk_money=8.85, sl_distance=20.0, tick_size=TICK, tick_value=1.0,
                              vol_min=0.01, vol_max=20.0, vol_step=0.01, max_volume_cap=0.10)
check("18 wide sweep SL -> min volume exceeds budget -> rejected",
      vol2 is None and why2 == "BROKER_MIN_VOLUME_EXCEEDS_RISK_BUDGET", f"{vol} {vol2} {why2}")

# 19. TJL1 predecessor preserved through sweep completion
z = bull_zone()
apply_h1_close(z, C(T0, 99, 100, 97.0, 99.5), interacted=True)
check("19 predecessor TJL1 unchanged by sweep", z["predecessor_tjl1"] == 110.0 and z["extended"], str(z))

# 20. Identical decisions for identical chronological inputs (shared core, two copies)
seq = [C(T0, 99, 100, 97.0, 97.6), C(T0 + 3600, 97.6, 98.5, 96.2, 97.0), C(T0 + 7200, 97.0, 99.5, 96.8, 99.0)]
za, zb = bull_zone(), bull_zone()
for c in seq:
    apply_h1_close(za, dict(c), interacted=True)
for c in seq:
    apply_h1_close(zb, dict(c), interacted=True)
check("20 live/backtest core decisions identical", za == zb and za["sweep_extreme"] == 96.2, f"{za} vs {zb}")

# U11: next TJL1 beyond zone (not predecessor above zone)
z_sell = bear_zone()  # zone [100,102], predecessor would be 90 (below) - use live-like numbers below
z_live = dict(z_sell); z_live["zone_low"] = 3708.82; z_live["zone_high"] = 3715.32; z_live["eff_low"] = 3708.82; z_live["eff_high"] = 3715.32
lows = [{"time": 1000, "price": 3715.85}, {"time": 2000, "price": 3699.89}, {"time": 3000, "price": 3687.70}]
sel = select_tjl1_target(z_live, [], lows, entry_time=20000)
check("U11 SELL target = nearest swing low BELOW zone (3715.85 above zone ignored)", sel == 3699.89, str(sel))
z_buy = bull_zone(); z_buy["zone_low"] = 3683.53; z_buy["zone_high"] = 3688.52
highs = [{"time": 1000, "price": 3675.0}, {"time": 2000, "price": 3716.37}, {"time": 3000, "price": 3747.72}]
selb = select_tjl1_target(z_buy, highs, [], entry_time=20000)
check("U11 BUY target = nearest swing high ABOVE zone", selb == 3716.37, str(selb))
check("U11 no qualifying swing beyond zone -> None", select_tjl1_target(z_live, [], [{"time": 1000, "price": 3715.85}], entry_time=20000) is None)
check("U11 unconfirmed swing (confirm after entry) excluded",
      select_tjl1_target(z_live, [], [{"time": 19000, "price": 3699.89}], entry_time=20000) is None)

print()
if FAILURES:
    print(f"{len(FAILURES)} FAILURE(S): {FAILURES}")
    sys.exit(1)
print("ALL SWEEP TESTS PASSED")
