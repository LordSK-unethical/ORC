"""BONZO L2 historical validation replay on Dukascopy data (~2 years full depth,
chronological, no lookahead). M5/H1 aggregated from M1 for consistency.
Reuses bonzo_system.strategy identically to the live service. Simulated fills
use documented assumptions from config.simulation_assumptions (spread proxy,
slippage, commission) applied to bid-based OHLC bars. This validates
implementation correctness and reports performance statistics; it does NOT
prove profitability. QML is counted as non-executable candidates (R1).
AOI trades under U10 V2 parameters (env-configurable; defaults match live config).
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
    broker_distance_ok, build_aoi_zones, build_tjl2_candidates, calculate_volume,
    confirmation_timing_ok, engulfing_direction, m5_engulfing_qualifies,
    qml_anchor_candidates, round_outward, select_tjl1_target, sl_buffer, sweep_sl_for_zone,
)
SL_MODE = os.environ.get("BONZO_SL_MODE", "sweep")  # 'sweep' (new) | 'boundary' (old)
OUT_NAME = os.environ.get("BONZO_OUT", "results_2y.json")
AOI_MIN_POINTS = int(os.environ.get("BONZO_AOI_MIN_POINTS", "4"))
AOI_PURITY = float(os.environ.get("BONZO_AOI_PURITY", "0.75"))
AOI_CONFIRM = os.environ.get("BONZO_AOI_CONFIRM", "dual")  # 'm1' | 'dual' (default = live U10 V2)
AOI_PAD = float(os.environ.get("BONZO_AOI_PAD_ATR", "0.0"))
AOI_ENABLED = os.environ.get("BONZO_AOI_ENABLED", "1") == "1"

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


def fetch_duka_m1():
    """Full-depth 2y M1 from Dukascopy (dukascopy-python v1 feed), cached to CSV."""
    import csv as csv_mod
    from datetime import timezone
    import dukascopy_python as dp

    cache = os.path.join(BASE, "validation", "duka_xauusd_m1_2y.csv")
    if os.path.exists(cache):
        rows = []
        with open(cache, newline="", encoding="utf-8") as fh:
            for r in csv_mod.DictReader(fh):
                rows.append((int(r["time"]), float(r["o"]), float(r["h"]), float(r["l"]), float(r["c"]), 0, 0, 0))
        print(f"loaded cached Dukascopy M1: {len(rows)} bars", flush=True)
        return rows
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=730)
    rows = []
    cur = start
    while cur < end:
        nxt = min(end, cur + timedelta(days=31))
        candles = list(dp.fetch_candles("XAU-USD", 1, dp.TimeUnit.MINUTE, dp.OfferSide.BID,
                                         cur, nxt, version=1))
        for c in candles:
            rows.append((int(c.timestamp.timestamp()), float(c.open), float(c.high),
                         float(c.low), float(c.close), 0, 0, 0))
        print(f"fetched {cur.date()}..{nxt.date()}: {len(candles)} (total {len(rows)})", flush=True)
        cur = nxt
    rows = sorted({r[0]: r for r in rows}.values())
    if rows:
        rows = rows[:-1]  # drop forming last bar
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    with open(cache, "w", newline="", encoding="utf-8") as fh:
        w = csv_mod.writer(fh)
        w.writerow(["time", "o", "h", "l", "c"])
        w.writerows((r[0], r[1], r[2], r[3], r[4]) for r in rows)
    print(f"cached Dukascopy M1: {len(rows)} bars -> {cache}", flush=True)
    return rows


def aggregate(rows, bucket_sec):
    buckets = {}
    for r in rows:
        b = (int(r[0]) // bucket_sec) * bucket_sec
        if b in buckets:
            o, h, l, c = buckets[b][1], max(buckets[b][2], r[2]), min(buckets[b][3], r[3]), r[4]
            buckets[b] = (b, o, h, l, c, 0, 0, 0)
        else:
            buckets[b] = (b, r[1], r[2], r[3], r[4], 0, 0, 0)
    return [buckets[k] for k in sorted(buckets)]


def main():
    tick_size = 0.01   # Dukascopy XAU/USD pipValue; matches live MT5 tick size
    tick_value = 1.0   # per 0.01 tick per lot (100oz contract), as live specs
    print("fetching Dukascopy M1 2y (cached after first run) ...", flush=True)
    m1_rows = fetch_duka_m1()
    if not m1_rows:
        print("INSUFFICIENT DATA", flush=True)
        return 1
    m5_rows = aggregate(m1_rows, 300)
    h1_rows = aggregate(m1_rows, 3600)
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
    m5_times = [c["time"] for c in m5]
    cur_aoi = {}             # zone_id -> AOI zone (current rebuild snapshot)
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
             "rejected_repeat_zone": 0, "unclassified_m1_breaks": 0,
             "sweeps_returned": 0, "sweeps_excessive": 0,
             "rejected_sweep_setup": 0, "rejected_broker_distance": 0,
             "aoi_rebuilds": 0, "aoi_zones_created": 0,
             "aoi_episodes_started": 0, "aoi_exit_no_legs": 0, "aoi_exit_m1_only": 0,
             "aoi_exit_m5_only": 0, "aoi_exit_both_legs_no_trade": 0,
             "aoi_passthrough_up": 0, "aoi_passthrough_down": 0, "aoi_ended_by_rebuild": 0,
             "aoi_direction_mismatch_skip": 0}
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
                    stats["sweeps_returned"] += 1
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
                elif ev == "EXCESSIVE":
                    stats["sweeps_excessive"] += 1
                    episodes.pop(zid, None)
            # AOI rebuild at H1 close (U10): trailing 300 completed M5 bars
            end_idx = bisect_right(m5_times, hc["time"] + 3300)
            if AOI_ENABLED and end_idx >= 10:
                for ozid, oz in list(cur_aoi.items()):
                    for k in bucket_keys(oz["eff_low"], oz["eff_high"]):
                        s = buckets.get(k)
                        if s:
                            s.discard(ozid)
                    zone_by_id.pop(ozid, None)
                    if episodes.pop(ozid, None) is not None:
                        stats["aoi_ended_by_rebuild"] += 1
                cur_aoi = {}
                window = m5[max(0, end_idx - 300):end_idx]
                new_aoi, _clusters, _noise = build_aoi_zones(
                    window, h1[:h1_ptr + 1], tick_size, hc["time"] + 3600, atr_wilder(window, 14),
                    min_points=AOI_MIN_POINTS, purity=AOI_PURITY, ref_price=hc["c"], pad_atr_mult=AOI_PAD)
                for oz in new_aoi:
                    cur_aoi[oz["zone_id"]] = oz
                    zone_by_id[oz["zone_id"]] = oz
                    bucket_add(oz)
                stats["aoi_rebuilds"] += 1
                stats["aoi_zones_created"] += len(new_aoi)
            interacted.clear()
            h1_ptr += 1

        # pending entry fills at this bar open (AOI snapshot may have been superseded -> cancel)
        if pending is not None:
            z = zone_by_id.get(pending["zone_id"])
            if z is not None and not z["invalidated"] and position is None:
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
                    side = "BELOW" if c < z["eff_low"] else ("ABOVE" if c > z["eff_high"] else "INSIDE")
                    if z["family"] == "AOI" and ((z["direction"] == "BUY" and side != "ABOVE") or
                                                 (z["direction"] == "SELL" and side != "BELOW")):
                        stats["aoi_direction_mismatch_skip"] += 1
                        continue
                    episodes[zid] = {"entry_time": t_open, "entry_side": side,
                                     "aoi_m1": False, "aoi_m5": False}
                    stats["episodes"] += 1
                    if z["family"] == "AOI":
                        stats["aoi_episodes_started"] += 1
            elif zid in episodes and not (z["eff_low"] < c < z["eff_high"]):
                ep = episodes.pop(zid, None)
                if ep is not None and z["family"] == "AOI":
                    if ep.get("aoi_m1") and ep.get("aoi_m5"):
                        stats["aoi_exit_both_legs_no_trade"] += 1
                    elif ep.get("aoi_m1"):
                        stats["aoi_exit_m1_only"] += 1
                    elif ep.get("aoi_m5"):
                        stats["aoi_exit_m5_only"] += 1
                    else:
                        stats["aoi_exit_no_legs"] += 1
                    if ep.get("entry_side") == "BELOW" and c > z["eff_high"]:
                        stats["aoi_passthrough_up"] += 1
                    elif ep.get("entry_side") == "ABOVE" and c < z["eff_low"]:
                        stats["aoi_passthrough_down"] += 1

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
                dual_aoi = (z["family"] == "AOI" and AOI_CONFIRM == "dual")
                m1_ok = m5_ok = False
                for tf, typ, direc, payload in conf_events:
                    if direc != z["direction"]:
                        continue
                    if tf == "M1":
                        if z["extended"]:
                            continue
                        if SL_MODE == "sweep" and not confirmation_timing_ok(z, t_close):
                            continue
                        if dual_aoi:
                            m1_ok = True
                            continue
                        chosen = (tf, typ, payload)
                        stats["confirmations_m1"] += 1
                        break
                    else:
                        if SL_MODE == "sweep" and not confirmation_timing_ok(z, t_close):
                            continue
                        qualifies, _ov = m5_engulfing_qualifies(m5[payload], z)
                        if qualifies:
                            if dual_aoi:
                                m5_ok = True
                                continue
                            chosen = (tf, typ, payload)
                            stats["confirmations_m5"] += 1
                            break
                if dual_aoi:
                    ep = episodes.get(zid, {})
                    ep["aoi_m1"] = ep.get("aoi_m1", False) or m1_ok
                    ep["aoi_m5"] = ep.get("aoi_m5", False) or m5_ok
                    if ep["aoi_m1"] and ep["aoi_m5"]:
                        chosen = ("DUAL", "M1+M5", None)
                        stats["confirmations_m1"] += 1
                        stats["confirmations_m5"] += 1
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
                if z["family"] == "TJL2":
                    tp = select_tjl1_target(z, hlabs, llabs, t_close)
                    tp_basis = "NEXT_BEYOND_ZONE"
                else:
                    tp = z["predecessor_tjl1"]
                    tp_basis = "PREDECESSOR"
                if tp is None:
                    stats["rejected_no_tjl1"] += 1
                    continue
                buf = sl_buffer(SPREAD, atr14)
                ref_price = c + SPREAD / 2 if z["direction"] == "BUY" else c - SPREAD / 2
                if SL_MODE == "sweep":
                    sl, sl_basis, sl_reason = sweep_sl_for_zone(z, buf, tick_size)
                    if sl is None:
                        stats["rejected_sweep_setup"] += 1
                        continue
                else:
                    sl_basis = "ZONE_BOUNDARY"
                    if z["direction"] == "BUY":
                        sl = round_outward(z["eff_low"] - buf, tick_size, "BUY_SL")
                    else:
                        sl = round_outward(z["eff_high"] + buf, tick_size, "SELL_SL")
                if z["direction"] == "BUY" and not tp > ref_price:
                    stats["rejected_tp_side"] += 1
                    continue
                if z["direction"] == "SELL" and not tp < ref_price:
                    stats["rejected_tp_side"] += 1
                    continue
                if not broker_distance_ok(ref_price, sl, tp, 70 * tick_size):
                    stats["rejected_broker_distance"] += 1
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
                pending = {"zone_id": zid, "family": z["family"], "direction": z["direction"],
                           "sl": round(sl, 2), "tp": round(tp, 2), "volume": vol,
                           "sl_basis": sl_basis, "tp_basis": tp_basis, "sweep_extreme": z.get("sweep_extreme"),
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

    def breakdown(keyfn):
        groups = {}
        for t in trades:
            k = keyfn(t)
            g = groups.setdefault(k, {"trades": 0, "net_pnl": 0.0})
            g["trades"] += 1
            g["net_pnl"] = round(g["net_pnl"] + t["net_pnl"], 2)
        return groups

    def avg(vals):
        return round(sum(vals) / len(vals), 4) if vals else None

    sl_dists = [abs(t["entry"] - t["sl"]) for t in trades]
    risks = [abs(t["entry"] - t["sl"]) / tick_size * tick_value * t["volume"] for t in trades]
    rrs = [abs(t["tp"] - t["entry"]) / abs(t["entry"] - t["sl"]) for t in trades if t["entry"] != t["sl"]]
    sl_hits = sum(1 for t in trades if t["reason"] == "SL")
    results = {
        "sl_mode": SL_MODE,
        "assumptions": {"start_balance": START_BALANCE, "spread_price": SPREAD, "slippage_per_side": SLIP,
                        "commission_per_lot_per_side_usd": COMM, "risk_pct": RISK["risk_per_trade_pct"],
                        "max_volume": RISK["max_volume"], "max_positions_sim": 1,
                        "aoi_params": {"min_points": AOI_MIN_POINTS, "purity": AOI_PURITY, "confirm": AOI_CONFIRM,
                                       "pad_atr_mult": AOI_PAD, "direction": "LOCATION"},
                        "note": "Simulation assumptions only; not broker facts. Passing does not prove profitability."},
        "data": {"H1": len(h1), "M5": len(m5), "M1": len(m1_rows),
                 "from": datetime.fromtimestamp(h1[0]["time"]).isoformat() if h1 else None,
                 "to": datetime.fromtimestamp(h1[-1]["time"]).isoformat() if h1 else None,
                 "scope_note": "Dukascopy XAU/USD BID M1 full 2y depth (dukascopy-python v1 feed), M5/H1 aggregated from M1. First 1000 M1 bars = tracker warmup (no confirmations). Pre-window D03 extensions not retro-applied (U8-B). Dukascopy prices may differ slightly from the live MT5 broker feed.",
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
                    "trades_per_month": round(len(trades) / (span_days / 30.44), 2),
                    "avg_stop_distance": avg(sl_dists),
                    "avg_monetary_risk_usd": avg(risks),
                    "avg_reward_risk": avg(rrs),
                    "sl_frequency_pct": round(100 * sl_hits / len(trades), 2) if trades else 0},
        "breakdowns": {
            "by_direction": breakdown(lambda t: t["direction"]),
            "by_family": breakdown(lambda t: t["family"]),
            "by_confirmation": breakdown(lambda t: f'{t["conf_tf"]}:{t["conf_type"]}'),
            "by_sl_basis": breakdown(lambda t: t.get("sl_basis", "ZONE_BOUNDARY")),
        },
        "family": {"TJL2": {"trades": len(trades), "net": round(balance - START_BALANCE, 2)},
                   "QML": {"trades": 0, "candidates_nonexecutable_R1": len(qml_candidates)}},
        "trades": trades,
    }
    out_dir = os.path.join(BASE, "validation")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, OUT_NAME), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)
    print(json.dumps({k: results[k] for k in ("sl_mode", "data", "events", "metrics", "breakdowns", "family")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
