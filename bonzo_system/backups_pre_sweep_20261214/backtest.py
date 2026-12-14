"""BONZO L2 historical validation replay (~2 years, chronological, no lookahead).

Reuses bonzo_system.strategy identically to the live service. Simulated fills
use documented assumptions from config.simulation_assumptions (spread proxy,
slippage, commission) applied to bid-based OHLC bars. This validates
implementation correctness and reports performance statistics; it does NOT
prove profitability. QML is counted as non-executable candidates (R1).
AOI is contextual and does not gate simulated trades (U7).
"""
import copy
import json
import os
import sys
from bisect import bisect_right
from datetime import datetime, timedelta

import MetaTrader5 as mt5

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strategy import (  # noqa: E402
    StructureTracker, apply_h1_close, arbitration_key, atr_wilder,
    build_tjl2_candidates, calculate_volume, engulfing_direction,
    m5_engulfing_qualifies, qml_anchor_candidates, round_outward, sl_buffer,
)

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
SIM = CFG["simulation_assumptions"]
RISK = CFG["risk"]
SPREAD = float(SIM["spread_price"])
SLIP = float(SIM["slippage_per_side_price"])
COMM = float(SIM["commission_per_lot_per_side_usd"])
START_BALANCE = 10000.0
TICK = 0.01
TICK_VALUE = 1.0
BUCKET = 25.0


def fetch(symbol, tf, d_from, d_to):
    rates = mt5.copy_rates_range(symbol, tf, d_from, d_to)
    if rates is None or len(rates) == 0:
        return []
    return rates.tolist()  # (time,o,h,l,c,tickvol,spread,realvol)


def fetch_chunked(symbol, tf, chunk=20000, cap=100000):
    """Full stored depth via copy_rates_from_pos chunks (broker cap ~100k bars).

    Returns completed bars only (forming last bar dropped), chronological.
    """
    rows_by_time = {}
    start = 0
    while start < cap:
        rates = mt5.copy_rates_from_pos(symbol, tf, start, chunk)
        if rates is None or len(rates) == 0:
            break
        for r in rates.tolist():
            rows_by_time[int(r[0])] = r
        if len(rates) < chunk:
            break
        start += chunk
    rows = [rows_by_time[k] for k in sorted(rows_by_time)]
    return rows[:-1] if rows else []  # drop forming candle


def to_dicts(rows):
    return [{"time": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4])}
            for r in rows]


def main():
    if not mt5.initialize():
        print("MT5 init failed", mt5.last_error())
        return 1
    symbol = "XAUUSD"
    si = mt5.symbol_info(symbol)
    tick_size = float(si.trade_tick_size)
    tick_value = float(si.trade_tick_value)
    d_to = datetime.now()
    d_from = d_to - timedelta(days=730)
    print("fetching full stored depth H1(2y range)/M5/M1(chunked) ...", flush=True)
    h1_rows = fetch(symbol, mt5.TIMEFRAME_H1, d_from, d_to)
    m5_rows = fetch_chunked(symbol, mt5.TIMEFRAME_M5)
    m1_rows = fetch_chunked(symbol, mt5.TIMEFRAME_M1)
    mt5.shutdown()
    if not m1_rows or not h1_rows:
        print("INSUFFICIENT DATA", len(h1_rows), len(m5_rows), len(m1_rows))
        return 1
    h1 = to_dicts(h1_rows)
    m5 = to_dicts(m5_rows)
    print(f"H1={len(h1)} M5={len(m5)} M1={len(m1_rows)}", flush=True)

    zones0, hlabs, llabs = build_tjl2_candidates(h1, tick_size)
    qml_candidates = qml_anchor_candidates(h1, tick_size)
    print(f"TJL2 candidates={len(zones0)} activated={sum(1 for z in zones0 if z['activated'])} "
          f"QML anchor candidates(non-exec R1)={len(qml_candidates)}", flush=True)

    # M5 engulfing events by close time
    m5_events = {}  # close_time -> (direction, candle_index)
    for i in range(1, len(m5)):
        d = engulfing_direction(m5[i - 1], m5[i])
        if d:
            m5_events[m5[i]["time"] + 300] = (d, i)

    # M1 MSS/CHoCH events via tracker (streaming tuples -> dict per bar)
    print("streaming M1 tracker ...", flush=True)
    m1_tracker = StructureTracker(2, 2, tick_size, "M1")
    m1_events = {}  # close_time -> [events]
    for r in m1_rows:
        bar = {"time": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4])}
        for ev in m1_tracker.feed(bar):
            m1_events.setdefault(bar["time"] + 60, []).append(ev)

    # Zones sorted by availability for staggered activation into the replay
    zones = copy.deepcopy(zones0)
    zones_by_avail = sorted([z for z in zones if z["available_from"] is not None],
                            key=lambda z: z["available_from"])
    avail_ptr = 0
    buckets = {}

    def bucket_keys(lo, hi):
        return range(int(lo // BUCKET), int(hi // BUCKET) + 1)

    def bucket_add(z):
        for k in bucket_keys(z["eff_low"], z["eff_high"]):
            buckets.setdefault(k, set()).add(z["zone_id"])

    def bucket_remove(z):
        for k in bucket_keys(z["eff_low"], z["eff_high"]):
            s = buckets.get(k)
            if s:
                s.discard(z["zone_id"])

    zone_by_id = {z["zone_id"]: z for z in zones}
    live_zones = []          # zones whose availability has begun (U8-A sweep set)
    sim_executed_zones = set()  # live-equivalent: one execution per zone ever
    episodes = {}   # zone_id -> {"entry_time": int}
    interacted = set()
    h1_ptr = 0
    atr14 = None
    balance = START_BALANCE
    peak = balance
    max_dd = 0.0
    position = None       # {zone_id,direction,entry,sl,tp,volume,risk_money,family,conf_type}
    pending = None        # fills at next M1 open
    trades = []
    stats = {"episodes": 0, "confirmations_m1": 0, "confirmations_m5": 0,
             "eligible": 0, "rejected_no_tjl1": 0, "rejected_occupied": 0,
             "rejected_tp_side": 0, "invalidated_open_episodes": 0,
             "rejected_repeat_zone": 0, "unclassified_m1_breaks": 0}
    consec_losses = 0
    max_consec_losses = 0

    def close_position(bar_time, raw_exit, reason):
        nonlocal position, balance, peak, max_dd, consec_losses, max_consec_losses
        p = position
        slip_exit = raw_exit - (SLIP if p["direction"] == "BUY" else -SLIP)
        gross = (slip_exit - p["entry"]) * (1 if p["direction"] == "BUY" else -1) \
            / tick_size * tick_value * p["volume"]
        comm = 2 * COMM * p["volume"]
        net = gross - comm
        balance += net
        peak = max(peak, balance)
        max_dd = max(max_dd, peak - balance)
        if net < 0:
            consec_losses += 1
            max_consec_losses = max(max_consec_losses, consec_losses)
        else:
            consec_losses = 0
        trades.append({**p, "exit_time": bar_time, "exit": round(slip_exit, 2),
                       "reason": reason, "net_pnl": round(net, 2)})
        position = None

    print("replaying ...", flush=True)
    for bar_idx, r in enumerate(m1_rows):
        t_open = int(r[0]); o, h, l, c = float(r[1]), float(r[2]), float(r[3]), float(r[4])
        t_close = t_open + 60

        # add zones whose availability has begun
        while avail_ptr < len(zones_by_avail) and zones_by_avail[avail_ptr]["available_from"] <= t_close:
            z = zones_by_avail[avail_ptr]
            live_zones.append(z)
            if not z["invalidated"]:
                bucket_add(z)
            avail_ptr += 1

        # completed H1 candles up to now: ATR + lifecycle
        while h1_ptr < len(h1) and h1[h1_ptr]["time"] + 3600 <= t_close:
            hc = h1[h1_ptr]
            atr14 = atr_wilder(h1[max(0, h1_ptr - 99):h1_ptr + 1], 14)
            for z in live_zones:
                zid = z["zone_id"]
                if z["invalidated"]:
                    continue
                before_low, before_high = z["eff_low"], z["eff_high"]
                ev = apply_h1_close(z, hc, zid in interacted)
                if ev == "EXTENDED":
                    bucket_remove(z)  # uses old eff bounds stored pre-call? bounds changed; rebuild below
                    # remove stale keys for old range then re-add with new range
                    for k in bucket_keys(before_low, before_high):
                        s = buckets.get(k)
                        if s:
                            s.discard(zid)
                    bucket_add(z)
                elif ev == "INVALIDATED":
                    for k in bucket_keys(before_low, before_high):
                        s = buckets.get(k)
                        if s:
                            s.discard(zid)
                    if zid in episodes:
                        episodes.pop(zid, None)
                        stats["invalidated_open_episodes"] += 1
            interacted.clear()
            h1_ptr += 1

        # pending entry fills at this bar open
        if pending is not None:
            z = zone_by_id[pending["zone_id"]]
            if not z["invalidated"] and position is None:
                adj = pending["direction"]
                entry = o + (SPREAD / 2 + SLIP if adj == "BUY" else -(SPREAD / 2 + SLIP))
                position = {**pending, "entry": round(entry, 2)}
                position.pop("fill_next_open", None)
            pending = None

        # position exits (SL first if both hit in bar)
        if position is not None:
            hit_sl = (position["direction"] == "BUY" and l <= position["sl"]) or \
                     (position["direction"] == "SELL" and h >= position["sl"])
            hit_tp = (position["direction"] == "BUY" and h >= position["tp"]) or \
                     (position["direction"] == "SELL" and l <= position["tp"])
            if hit_sl:
                close_position(t_close, position["sl"], "SL")
            elif hit_tp:
                close_position(t_close, position["tp"], "TP")

        # zone interaction via price buckets
        cand_ids = set()
        for k in bucket_keys(l, h):
            cand_ids.update(buckets.get(k, set()))
        for zid in cand_ids:
            z = zone_by_id[zid]
            if z["invalidated"] or z["available_from"] > t_close:
                continue
            if l < z["eff_high"] and h > z["eff_low"]:
                interacted.add(zid)
                if zid not in episodes:
                    episodes[zid] = {"entry_time": t_open}
                    stats["episodes"] += 1
            elif zid in episodes and not (z["eff_low"] < c < z["eff_high"]):
                episodes.pop(zid, None)

        # confirmations at this close
        conf_events = []
        for ev in m1_events.get(t_close, []):
            if ev["type"] == "UNCLASSIFIED_BREAK":
                stats["unclassified_m1_breaks"] += 1
                continue
            if ev["type"] in ("MSS", "CHoCH"):
                conf_events.append(("M1", ev["type"], ev["direction"], ev))
        if t_close in m5_events:
            d, idx = m5_events[t_close]
            conf_events.append(("M5", "ENGULFING", d, idx))
        if conf_events and episodes and bar_idx > 1000:  # M1 tracker warmup
            chosen_map = {}
            for zid in list(episodes):
                z = zone_by_id[zid]
                if z["invalidated"]:
                    continue
                chosen = None
                for tf, typ, direc, payload in conf_events:
                    if direc != z["direction"]:
                        continue
                    if tf == "M1":
                        if z["extended"]:
                            continue
                        chosen = (tf, typ, payload)
                        stats["confirmations_m1"] += 1
                        break
                    else:
                        qualifies, _ov = m5_engulfing_qualifies(m5[payload], z)
                        if qualifies:
                            chosen = (tf, typ, payload)
                            stats["confirmations_m5"] += 1
                            break
                if chosen:
                    chosen_map[zid] = chosen
            # U8-E deterministic arbitration order before eligibility
            ordered = sorted(chosen_map.items(), key=lambda kv: arbitration_key(
                t_close, t_close, zone_by_id[kv[0]]["activation_time"] or 0,
                zone_by_id[kv[0]]["origin_time"], kv[0]))
            for zid, chosen in ordered:
                z = zone_by_id[zid]
                if zid in sim_executed_zones:
                    stats["rejected_repeat_zone"] += 1
                    episodes.pop(zid, None)
                    continue
                episodes.pop(zid, None)
                # eligibility (sim)
                if position is not None or pending is not None:
                    stats["rejected_occupied"] += 1
                    continue
                tp = z["predecessor_tjl1"]
                if tp is None:
                    stats["rejected_no_tjl1"] += 1
                    continue
                buf = sl_buffer(SPREAD, atr14)
                if z["direction"] == "BUY":
                    sl = round_outward(z["eff_low"] - buf, tick_size, "BUY_SL")
                    ref_price = c + SPREAD / 2
                    if not tp > ref_price:
                        stats["rejected_tp_side"] += 1
                        continue
                else:
                    sl = round_outward(z["eff_high"] + buf, tick_size, "SELL_SL")
                    ref_price = c - SPREAD / 2
                    if not tp < ref_price:
                        stats["rejected_tp_side"] += 1
                        continue
                sl_dist = abs(ref_price - sl)
                risk_money = balance * float(RISK["risk_per_trade_pct"]) / 100.0
                vol, why = calculate_volume(risk_money, sl_dist, tick_size, tick_value,
                                            0.01, 20.0, 0.01, float(RISK["max_volume"]))
                if vol is None:
                    stats["rejected_occupied"] += 0  # counted below via eligible check
                    continue
                stats["eligible"] += 1
                sim_executed_zones.add(zid)
                pending = {"zone_id": zid, "family": "TJL2", "direction": z["direction"],
                           "sl": round(sl, 2), "tp": round(tp, 2), "volume": vol,
                           "conf_type": chosen[1], "conf_tf": chosen[0],
                           "conf_time": t_close, "fill_next_open": True}

    if position is not None:
        last_close = float(m1_rows[-1][4])
        close_position(int(m1_rows[-1][0]) + 60, last_close, "END_OF_DATA")

    wins = [t for t in trades if t["net_pnl"] > 0]
    losses = [t for t in trades if t["net_pnl"] <= 0]
    gross_w = sum(t["net_pnl"] for t in wins)
    gross_l = abs(sum(t["net_pnl"] for t in losses))
    pf = (gross_w / gross_l) if gross_l > 0 else None
    span_days = max((int(m1_rows[-1][0]) - int(m1_rows[0][0])) / 86400.0, 1) if m1_rows else 1
    results = {
        "assumptions": {"start_balance": START_BALANCE, "spread_price": SPREAD, "slippage_per_side": SLIP,
                        "commission_per_lot_per_side_usd": COMM, "risk_pct": RISK["risk_per_trade_pct"],
                        "max_volume": RISK["max_volume"], "max_positions_sim": 1,
                        "note": "Simulation assumptions only; not broker facts. Passing does not prove profitability."},
        "data": {"H1": len(h1), "M5": len(m5), "M1": len(m1_rows),
                 "from": datetime.fromtimestamp(h1[0]["time"]).isoformat() if h1 else None,
                 "to": datetime.fromtimestamp(h1[-1]["time"]).isoformat() if h1 else None,
                 "scope_note": "Broker terminal storage caps at 100k bars/TF: full 2y execution replay impossible for M1/M5. Execution replay covers full stored M1 depth; H1 structural counts cover ~2y. First 1000 M1 bars = tracker warmup (no confirmations). Pre-window D03 extensions not retro-applied (U8-B).",
                 "M5_from": datetime.fromtimestamp(m5[0]["time"]).isoformat() if m5 else None,
                 "M1_from": datetime.fromtimestamp(m1_rows[0][0]).isoformat() if m1_rows else None},
        "events": {**stats, "tjl2_candidates": len(zones0),
                   "tjl2_activated": sum(1 for z in zones0 if z["activated"]),
                   "qml_candidates_nonexecutable_R1": len(qml_candidates),
                   "m1_mss_events": sum(1 for evs in m1_events.values() for e in evs if e["type"] == "MSS"),
                   "m1_choch_events": sum(1 for evs in m1_events.values() for e in evs if e["type"] == "CHoCH")},
        "metrics": {"trades": len(trades), "wins": len(wins), "win_rate_pct": round(100 * len(wins) / len(trades), 2) if trades else 0,
                    "profit_factor": round(pf, 3) if pf is not None else None,
                    "expectancy_usd": round(balance - START_BALANCE, 2) and round((balance - START_BALANCE) / len(trades), 2) if trades else 0,
                    "net_pnl": round(balance - START_BALANCE, 2), "final_balance": round(balance, 2),
                    "max_drawdown_usd": round(max_dd, 2),
                    "max_consecutive_losses": max_consec_losses,
                    "trades_per_month": round(len(trades) / (span_days / 30.44), 2)},
        "family": {"TJL2": {"trades": len(trades), "net": round(balance - START_BALANCE, 2)},
                   "QML": {"trades": 0, "candidates_nonexecutable_R1": len(qml_candidates)}},
        "trades": trades,
    }
    out_dir = os.path.join(BASE, "validation")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "results_2y.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)
    print(json.dumps({k: results[k] for k in ("data", "events", "metrics", "family")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
