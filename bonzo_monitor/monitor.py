"""BONZO L2 observation-only monitoring service (Phase D).

READ-ONLY by construction: this module only calls MT5 market-data /
account-information functions. It contains no order submission, order
modification, position closing, or pending-order calls of any kind, and
no such identifiers appear in this file (verifiable by grep).

Strategy rules come from the BONZO L2 skill (bonzo-l2-strategy-understanding).
Unresolved specifications (skill section 18) are NEVER invented here:
  - MSS / CHoCH operational definitions (U1/U2): M1 structural breaks are
    logged as UNCLASSIFIED events, never certified as MSS or CHoCH.
  - QML formation lifecycle (U5): no QML zones are certified or monitored
    as eligible; swing anchors are informational only.
  - AOI clustering parameters (U7): AOI is not computed.
  - Zone invalidation trigger (U8): invalidation is never declared.
  - SL buffer (U3) / TJL1 selection (U4): no SL/TP values are produced.

Operational constants below (poll intervals, lookbacks, proximity alert
distance) are monitoring configuration, NOT strategy parameters.
"""

import json
import os
import signal
import sys
import time
from datetime import datetime, timezone

import MetaTrader5 as mt5

# ----------------------------- configuration -----------------------------
SYMBOL_PREFERENCE = ["XAUUSD"]
POLL_SECONDS = 0.5                 # tick polling interval
CANDLE_CHECK_SECONDS = 2.0         # how often to check for candle closes
POSITION_REFRESH_SECONDS = 15.0    # account/position monitor (required: 15s)
STALE_TICK_SECONDS = 30.0          # stale-tick threshold (operational)
PROXIMITY_PRICE = 5.0              # alert distance in price units (operational)
H1_LOOKBACK = 1000                 # completed H1 candles retrieved
M5_LOOKBACK = 300
M1_LOOKBACK = 300
RECONNECT_BACKOFF_SECONDS = 10.0

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_DIR = os.path.join(BASE_DIR, "state")
LOG_DIR = os.path.join(BASE_DIR, "logs")
STATE_PATH = os.path.join(STATE_DIR, "state.json")
EVENTS_PATH = os.path.join(LOG_DIR, "events.jsonl")
PID_PATH = os.path.join(BASE_DIR, "monitor.pid")

os.makedirs(STATE_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

STOP = False


def _handle_stop(signum, frame):  # noqa: ARG001
    global STOP
    STOP = True


signal.signal(signal.SIGINT, _handle_stop)
signal.signal(signal.SIGTERM, _handle_stop)


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def log_event(event_type, payload):
    rec = {"ts": now_iso(), "event": event_type, **payload}
    with open(EVENTS_PATH, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
    print(f"[{rec['ts']}] {event_type} {payload}", flush=True)


def write_state(state):
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, default=str)
    # Windows: a concurrent reader can briefly deny the replace; retry.
    for attempt in range(10):
        try:
            os.replace(tmp, STATE_PATH)
            return
        except PermissionError:
            if attempt == 9:
                raise
            time.sleep(0.05)


def pid_alive(pid):
    if not pid:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


# ------------------------- MT5 read-only helpers -------------------------

def mt5_connect():
    if not mt5.initialize():
        return False, mt5.last_error()
    return True, None


def choose_symbol():
    syms = mt5.symbols_get()
    names = [s.name for s in syms] if syms else []
    for want in SYMBOL_PREFERENCE:
        if want in names:
            return want, names
    gold = [n for n in names if "XAU" in n.upper() or "GOLD" in n.upper()]
    return (gold[0] if gold else None), names


def completed_rates(symbol, timeframe, count):
    """Completed candles only (start_pos=1 skips the forming candle)."""
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 1, count)
    if rates is None or len(rates) == 0:
        return None
    return rates


def candle_time(rates):
    return int(rates[-1]["time"]) if rates is not None else None


# --------------------------- structure logic -----------------------------
# Approved rules only: H1 pivots 1L/1R, M1 pivots 2L/2R, TJL2 geometry,
# D02 activation, D03 extension (mechanical first-sweep detection).

def find_swings(rates, left, right):
    highs, lows = [], []
    n = len(rates)
    for i in range(left, n - right):
        h = float(rates[i]["high"])
        l = float(rates[i]["low"])
        if all(h > float(rates[i - k]["high"]) for k in range(1, left + 1)) and \
           all(h > float(rates[i + k]["high"]) for k in range(1, right + 1)):
            highs.append(i)
        if all(l < float(rates[i - k]["low"]) for k in range(1, left + 1)) and \
           all(l < float(rates[i + k]["low"]) for k in range(1, right + 1)):
            lows.append(i)
    return highs, lows


def tag_swings(rates, indices, kind):
    """kind 'H' -> HH/LH, kind 'L' -> HL/LL relative to previous swing."""
    out = []
    prev = None
    for idx in indices:
        price = float(rates[idx]["high"] if kind == "H" else rates[idx]["low"])
        if prev is None:
            tag = "first"
        elif kind == "H":
            tag = "HH" if price > prev else ("LH" if price < prev else "EQ")
        else:
            tag = "HL" if price > prev else ("LL" if price < prev else "EQ")
        out.append({"index": int(idx), "time": int(rates[idx]["time"]),
                    "price": price, "tag": tag})
        prev = price
    return out


def first_sweep(rates, start_index, zone_low, zone_high, direction):
    """D03 mechanical check: wick crosses outer boundary, close back inside.

    Bullish: low < zone_low and close > zone_low.
    Bearish: high > zone_high and close < zone_high.
    Returns candle time (int) of first qualifying sweep or None.
    """
    for j in range(start_index, len(rates)):
        low = float(rates[j]["low"])
        high = float(rates[j]["high"])
        close = float(rates[j]["close"])
        if direction == "BUY" and low < zone_low and close > zone_low:
            return int(rates[j]["time"])
        if direction == "SELL" and high > zone_high and close < zone_high:
            return int(rates[j]["time"])
    return None


def build_zone_register(rates, bid):
    """Build TJL2 candidate register from completed H1 candles (1L/1R)."""
    highs_idx, lows_idx = find_swings(rates, 1, 1)
    hlabs = tag_swings(rates, highs_idx, "H")
    llabs = tag_swings(rates, lows_idx, "L")
    zones = []

    def prev_price_before(tags, price_key, index):
        prevs = [t for t in tags if t["index"] < index]
        return prevs[-1][price_key] if prevs else None

    # Bullish TJL2 at HL: zone = [wick low, bottom of body]
    for s in llabs:
        if s["tag"] != "HL":
            continue
        i = s["index"]
        c = rates[i]
        body_bot = min(float(c["open"]), float(c["close"]))
        wick_low = float(c["low"])
        prev_high = prev_price_before(hlabs, "price", i)
        act = next((t for t in hlabs
                    if t["index"] > i and (prev_high is None or t["price"] > prev_high)), None)
        width = body_bot - wick_low
        # Historical sweeps are NOT retroactively applied: D03 does not
        # specify sweep locality/proximity (unresolved, U8-adjacent), and a
        # naive all-history scan marks almost every old zone "extended"
        # (verified empirically: 177/208). Extension is therefore detected
        # LIVE ONLY, on completed H1 candles during a zone interaction.
        sweep_t = None
        eff_low, eff_high = wick_low, body_bot
        zones.append({
            "zone_id": f"TJL2-BULLISH@{s['time']}",
            "family": "TJL2", "direction": "BUY", "origin_tag": "HL",
            "origin_time": s["time"], "zone_low": round(wick_low, 2),
            "zone_high": round(body_bot, 2), "width": round(width, 3),
            "activated": act is not None,
            "activation_time": act["time"] if act else None,
            "available_from": act["time"] + 3600 if act else None,
            "extended": sweep_t is not None,
            "sweep_time": sweep_t,
            "eff_low": round(eff_low, 2), "eff_high": round(eff_high, 2),
            "validity_note": "INVALIDATION_RULE_UNRESOLVED_U8",
        })

    # Bearish TJL2 at LH: zone = [top of body, wick high]
    for s in hlabs:
        if s["tag"] != "LH":
            continue
        i = s["index"]
        c = rates[i]
        body_top = max(float(c["open"]), float(c["close"]))
        wick_high = float(c["high"])
        prev_low = prev_price_before(llabs, "price", i)
        act = next((t for t in llabs
                    if t["index"] > i and (prev_low is None or t["price"] < prev_low)), None)
        width = wick_high - body_top
        sweep_t = None  # live detection only; see bullish branch note
        eff_low, eff_high = body_top, wick_high
        zones.append({
            "zone_id": f"TJL2-BEARISH@{s['time']}",
            "family": "TJL2", "direction": "SELL", "origin_tag": "LH",
            "origin_time": s["time"], "zone_low": round(body_top, 2),
            "zone_high": round(wick_high, 2), "width": round(width, 3),
            "activated": act is not None,
            "activation_time": act["time"] if act else None,
            "available_from": act["time"] + 3600 if act else None,
            "extended": sweep_t is not None,
            "sweep_time": sweep_t,
            "eff_low": round(eff_low, 2), "eff_high": round(eff_high, 2),
            "validity_note": "INVALIDATION_RULE_UNRESOLVED_U8",
        })

    zones.sort(key=lambda z: z["origin_time"])
    structure = {
        "last_swing_highs": hlabs[-6:],
        "last_swing_lows": llabs[-6:],
    }
    return zones, structure


def nearest_zones(zones, bid):
    active = [z for z in zones if z["activated"]]
    above = sorted([z for z in active if z["eff_low"] > bid], key=lambda z: z["eff_low"])
    below = sorted([z for z in active if z["eff_high"] < bid], key=lambda z: -z["eff_high"])
    return (above[0] if above else None), (below[0] if below else None)


# --------------------------- confirmation --------------------------------

def body_span(candle):
    o, c = float(candle["open"]), float(candle["close"])
    return min(o, c), max(o, c)


def check_m5_engulfing(rates, zone):
    """Completed-candle engulfing check -> candidate descriptor or None.

    Established rule: engulfing body must overlap >=50% of the TJL2 zone.
    Overlap is reported against BOTH the original span and the effective
    (possibly extended) span; the event is a candidate only, never a trade.
    """
    if rates is None or len(rates) < 2:
        return None
    prev, cur = rates[-2], rates[-1]
    plo, phi = body_span(prev)
    clo, chi = body_span(cur)
    bullish_engulf = clo <= plo and chi >= phi and float(cur["close"]) > float(cur["open"])
    bearish_engulf = clo <= plo and chi >= phi and float(cur["close"]) < float(cur["open"])
    direction_ok = (zone["direction"] == "BUY" and bullish_engulf) or \
                   (zone["direction"] == "SELL" and bearish_engulf)
    if not direction_ok:
        return None

    def overlap_pct(zlo, zhi):
        width = zhi - zlo
        if width <= 0:
            return 0.0
        ov = max(0.0, min(chi, zhi) - max(clo, zlo))
        return round(100.0 * ov / width, 1)

    pct_orig = overlap_pct(zone["zone_low"], zone["zone_high"])
    pct_eff = overlap_pct(zone["eff_low"], zone["eff_high"])
    return {
        "candle_time": int(cur["time"]),
        "engulfing_direction": "BULLISH" if bullish_engulf else "BEARISH",
        "body_low": round(clo, 2), "body_high": round(chi, 2),
        "overlap_pct_original_zone": pct_orig,
        "overlap_pct_effective_zone": pct_eff,
        "meets_50pct_original": pct_orig >= 50.0,
        "meets_50pct_effective": pct_eff >= 50.0,
        "extended_zone_m5_only_applies": bool(zone["extended"]),
    }


def latest_m1_break(rates):
    """Descriptive M1 (2L/2R) swing-break flags. NOT MSS/CHoCH certification:
    operational definitions are unresolved (U1/U2), so identities are never
    assigned here."""
    if rates is None or len(rates) < 10:
        return None
    highs_idx, lows_idx = find_swings(rates, 2, 2)
    hlabs = tag_swings(rates, highs_idx, "H")
    llabs = tag_swings(rates, lows_idx, "L")
    last_high = hlabs[-1] if len(hlabs) >= 2 else None
    last_low = llabs[-1] if len(llabs) >= 2 else None
    return {
        "last_swing_high": last_high,
        "last_swing_low": last_low,
        "bullish_break": bool(last_high and last_high["tag"] == "HH"),
        "bearish_break": bool(last_low and last_low["tag"] == "LL"),
    }


# ----------------------------- positions ---------------------------------

def position_snapshot(symbol):
    ai = mt5.account_info()
    positions = mt5.positions_get(symbol=symbol) or []
    orders = mt5.orders_get(symbol=symbol) or []
    pos_list = []
    for p in positions:
        ti = mt5.symbol_info_tick(symbol)
        pos_list.append({
            "ticket": int(p.ticket),
            "direction": "BUY" if p.type == 0 else "SELL",
            "volume": float(p.volume),
            "price_open": float(p.price_open),
            "current_price": float(ti.bid if p.type == 0 else ti.ask) if ti else None,
            "sl": float(p.sl), "tp": float(p.tp),
            "profit": float(p.profit), "swap": float(p.swap),
            "net_profit_best_available": round(float(p.profit) + float(p.swap), 2),
            "comment": p.comment,
        })
    return {
        "balance": float(ai.balance) if ai else None,
        "equity": float(ai.equity) if ai else None,
        "margin": float(ai.margin) if ai else None,
        "margin_free": float(ai.margin_free) if ai else None,
        "positions": pos_list,
        "pending_orders_count": len(orders),
        "pending_orders_readonly_note": "listed only; never modified by this service",
    }


def snapshot_key(snap):
    return json.dumps(snap, sort_keys=True, default=str)


# -------------------------------- main ------------------------------------

def main():
    # Singleton guard via pid file.
    if os.path.exists(PID_PATH):
        try:
            with open(PID_PATH) as fh:
                old_pid = int(fh.read().strip())
            if pid_alive(old_pid) and old_pid != os.getpid():
                print(f"Monitor already running (pid {old_pid}); exiting.")
                return 1
        except (ValueError, OSError):
            pass
    with open(PID_PATH, "w") as fh:
        fh.write(str(os.getpid()))

    ok, err = mt5_connect()
    if not ok:
        log_event("MT5_CONNECT_FAILED", {"error": err,
                                          "action": "retrying with backoff (read-only service stays up)"})
    symbol, _ = (choose_symbol() if ok else (None, []))
    if symbol:
        mt5.symbol_select(symbol, True)
    log_event("SERVICE_STARTED", {
        "pid": os.getpid(), "symbol": symbol, "mode": "OBSERVATION_ONLY",
        "unresolved": ["U1_MSS", "U2_CHoCH", "U3_SL_BUFFER", "U4_TJL1_SELECTION",
                       "U5_QML_LIFECYCLE", "U6_ZONE_MERGING", "U7_AOI_PARAMS", "U8_SECONDARY"],
    })

    zones = []
    structure = {}
    inside_state = {}        # zone_id -> bool (currently strictly inside)
    proximity_state = {}     # zone_id -> bool (proximity alert already sent)
    emitted_m1_breaks = {}   # zone_id -> set(swing_time)
    inside_since = {}        # zone_id -> tick time (str)
    awaiting = {}            # zone_id -> opportunity state string
    interacted_since_h1 = set()  # zone_ids entered since last H1 close (live D03 checks)
    last_h1_time = last_m5_time = last_m1_time = None
    last_tick_time = None
    last_tick_change_wall = time.time()
    stale_active = False
    disconnected_active = False
    last_position_refresh = 0.0
    last_positions_key = None
    last_candle_check = 0.0
    first_register_build = True

    def rebuild_zones(bid, reason):
        nonlocal zones, structure, first_register_build
        rates = completed_rates(symbol, mt5.TIMEFRAME_H1, H1_LOOKBACK)
        if rates is None:
            return
        old_by_id = {z["zone_id"]: z for z in zones}
        zones, structure = build_zone_register(rates, bid)
        # Carry over live-detected extensions across rebuilds.
        for z in zones:
            old = old_by_id.get(z["zone_id"])
            if old and old.get("extended"):
                z["extended"] = True
                z["sweep_time"] = old["sweep_time"]
                z["eff_low"] = old["eff_low"]
                z["eff_high"] = old["eff_high"]
        new_extended = {z["zone_id"] for z in zones if z["extended"]}
        active = [z for z in zones if z["activated"]]
        above, below = nearest_zones(zones, bid) if bid else (None, None)
        log_event("ZONE_REGISTER_BUILT", {
            "reason": reason, "candidates": len(zones), "activated": len(active),
            "extended_count": len(new_extended),
            "nearest_activated_above": above, "nearest_activated_below": below,
            "note": "QML none certified (U5); AOI not computed (U7); invalidation never declared (U8); extension live-detection only (historical sweep locality unresolved)",
        })
        first_register_build = False

    bid = ask = None
    if symbol:
        ti0 = mt5.symbol_info_tick(symbol)
        if ti0:
            bid, ask = float(ti0.bid), float(ti0.ask)
            rebuild_zones(bid, "initial")

    while not STOP:
        try:
            # --- connection health / controlled reconnection ---
            ti = mt5.terminal_info()
            connected = bool(ti and ti.connected)
            if not connected:
                if not disconnected_active:
                    log_event("MT5_DISCONNECTED", {"action": "no new events from stale data; attempting controlled reconnection"})
                    disconnected_active = True
                ok2, err2 = mt5_connect()
                if not ok2:
                    time.sleep(RECONNECT_BACKOFF_SECONDS)
                    continue
                if symbol:
                    mt5.symbol_select(symbol, True)
                # Reconcile actual state after reconnect before resuming.
                last_positions_key = None
                last_position_refresh = 0.0
                inside_state.clear()
                proximity_state.clear()
                log_event("MT5_RECONNECTED", {"error": err2, "action": "state reconciled from MT5 before resuming"})
                disconnected_active = False
                ti = mt5.terminal_info()
                connected = bool(ti and ti.connected)

            # --- tick monitoring ---
            tick = mt5.symbol_info_tick(symbol) if symbol else None
            if tick:
                bid, ask = float(tick.bid), float(tick.ask)
                tick_time = int(tick.time)
                if tick_time != last_tick_time:
                    last_tick_time = tick_time
                    last_tick_change_wall = time.time()
                    if stale_active:
                        stale_active = False
                        log_event("TICK_FEED_RECOVERED", {"tick_time": tick_time})
                elif time.time() - last_tick_change_wall > STALE_TICK_SECONDS and not stale_active:
                    stale_active = True
                    log_event("STALE_TICK", {"last_tick_time": last_tick_time,
                                              "seconds_since_change": round(time.time() - last_tick_change_wall, 1),
                                              "note": "feed may be closed/stalled; no decisions from stale ticks"})

                # --- zone proximity / strict-interior entry / exit ---
                if zones and bid is not None:
                    active_zones = [z for z in zones if z["activated"]]
                    above, below = nearest_zones(zones, bid)
                    nearest = [z for z in (above, below) if z]
                    for z in nearest:
                        if bid < z["eff_low"]:
                            dist = z["eff_low"] - bid
                        elif bid > z["eff_high"]:
                            dist = bid - z["eff_high"]
                        else:
                            dist = 0.0
                        zid = z["zone_id"]
                        if dist <= PROXIMITY_PRICE and not proximity_state.get(zid):
                            proximity_state[zid] = True
                            log_event("ZONE_PROXIMITY", {
                                "zone_id": zid, "family": z["family"], "direction": z["direction"],
                                "effective_zone": [z["eff_low"], z["eff_high"]],
                                "bid": bid, "distance": round(dist, 2),
                                "extended": z["extended"],
                                "note": "operational proximity alert (not a strategy parameter)",
                            })
                        elif dist > PROXIMITY_PRICE * 1.5:
                            proximity_state[zid] = False

                    for z in active_zones:
                        zid = z["zone_id"]
                        inside = z["eff_low"] < bid < z["eff_high"]  # strict interior only
                        was = inside_state.get(zid, False)
                        if inside and not was:
                            inside_state[zid] = True
                            inside_since[zid] = tick_time
                            awaiting[zid] = "AWAITING_CONFIRMATION"
                            interacted_since_h1.add(zid)
                            log_event("ZONE_ENTRY_DETECTED", {
                                "zone_id": zid, "family": z["family"], "direction": z["direction"],
                                "original_zone": [z["zone_low"], z["zone_high"]],
                                "effective_zone": [z["eff_low"], z["eff_high"]],
                                "extended": z["extended"],
                                "bid": bid, "tick_time": tick_time,
                                "interaction": "STRICTLY_INSIDE",
                                "state": "AWAITING_CONFIRMATION",
                                "next_action": "MONITOR M5 ENGULFING" + (" ONLY (extended TJL2)" if z["extended"] else " / M1 BREAKS (UNCLASSIFIED, U1/U2)"),
                                "alert_only": True,
                            })
                        elif was and not inside:
                            inside_state[zid] = False
                            awaiting.pop(zid, None)
                            inside_since.pop(zid, None)
                            log_event("ZONE_EXIT_DETECTED", {
                                "zone_id": zid, "bid": bid, "tick_time": tick_time,
                                "note": "left strictly-inside zone; confirmation monitoring for this zone stopped",
                            })

            # --- candle-close processing (completed candles only) ---
            wall = time.time()
            if symbol and wall - last_candle_check >= CANDLE_CHECK_SECONDS:
                last_candle_check = wall
                m1r = completed_rates(symbol, mt5.TIMEFRAME_M1, 1)
                m1_t = candle_time(m1r)
                if m1_t is not None and m1_t != last_m1_time:
                    first_m1 = last_m1_time is None
                    last_m1_time = m1_t
                    if not first_m1 and awaiting:
                        m1_rates = completed_rates(symbol, mt5.TIMEFRAME_M1, M1_LOOKBACK)
                        brk = latest_m1_break(m1_rates)
                        if brk:
                            for zid in list(awaiting):
                                z = next((zz for zz in zones if zz["zone_id"] == zid), None)
                                if not z:
                                    continue
                                agree = (z["direction"] == "BUY" and brk["bullish_break"]) or \
                                        (z["direction"] == "SELL" and brk["bearish_break"])
                                swing = brk["last_swing_high"] if z["direction"] == "BUY" else brk["last_swing_low"]
                                stime = swing["time"] if swing else None
                                emitted_m1_breaks.setdefault(zid, set())
                                if agree and stime is not None and stime not in emitted_m1_breaks[zid]:
                                    emitted_m1_breaks[zid].add(stime)
                                    log_event("M1_STRUCTURAL_BREAK_UNCLASSIFIED", {
                                        "zone_id": zid, "direction": z["direction"],
                                        "swing_time": stime, "swing": swing,
                                        "extended_zone": z["extended"],
                                        "classification": "UNRESOLVED_U1_U2_NOT_MSS_OR_CHoCH_CERTIFIED",
                                        "note": ("M1 alone insufficient for extended TJL2" if z["extended"]
                                                 else "operational MSS/CHoCH definitions unresolved"),
                                    })
                m5r = completed_rates(symbol, mt5.TIMEFRAME_M5, 1)
                m5_t = candle_time(m5r)
                if m5_t is not None and m5_t != last_m5_time:
                    first_m5 = last_m5_time is None
                    last_m5_time = m5_t
                    if not first_m5 and awaiting:
                        m5_rates = completed_rates(symbol, mt5.TIMEFRAME_M5, M5_LOOKBACK)
                        for zid in list(awaiting):
                            z = next((zz for zz in zones if zz["zone_id"] == zid), None)
                            if not z:
                                continue
                            cand = check_m5_engulfing(m5_rates, z)
                            if cand:
                                log_event("M5_ENGULFING_CANDIDATE", {
                                    "zone_id": zid, "direction": z["direction"], **cand,
                                    "status": "CONFIRMATION_CANDIDATE_OBSERVATION_ONLY",
                                    "note": "no execution in Phase D; >=50% rule evaluated vs original and effective spans",
                                })
                h1r = completed_rates(symbol, mt5.TIMEFRAME_H1, 1)
                h1_t = candle_time(h1r)
                if h1_t is not None and h1_t != last_h1_time:
                    first_h1 = last_h1_time is None
                    last_h1_time = h1_t
                    if not first_h1 and bid is not None:
                        # Live D03 extension check on the just-completed H1
                        # candle, only for zones interacted with this hour.
                        h1pair = completed_rates(symbol, mt5.TIMEFRAME_H1, 2)
                        if h1pair is not None and len(h1pair) >= 1 and interacted_since_h1:
                            last_h1 = h1pair[-1]
                            for zid in sorted(interacted_since_h1):
                                z = next((zz for zz in zones if zz["zone_id"] == zid), None)
                                if not z or z["extended"] or z["available_from"] is None:
                                    continue
                                if int(z["available_from"]) > int(last_h1["time"]):
                                    continue
                                lo, hi, cl = float(last_h1["low"]), float(last_h1["high"]), float(last_h1["close"])
                                swept = (z["direction"] == "BUY" and lo < z["zone_low"] and cl > z["zone_low"]) or \
                                        (z["direction"] == "SELL" and hi > z["zone_high"] and cl < z["zone_high"])
                                if swept and z["width"] > 0:
                                    z["extended"] = True
                                    z["sweep_time"] = int(last_h1["time"])
                                    if z["direction"] == "BUY":
                                        z["eff_low"] = round(z["zone_low"] - 1.5 * z["width"], 2)
                                    else:
                                        z["eff_high"] = round(z["zone_high"] + 1.5 * z["width"], 2)
                                    log_event("ZONE_EXTENSION_DETECTED", {
                                        "zone_id": zid, "direction": z["direction"],
                                        "sweep_candle_time": int(last_h1["time"]),
                                        "original": [z["zone_low"], z["zone_high"]],
                                        "effective": [z["eff_low"], z["eff_high"]],
                                        "note": "D03 live sweep during interaction; total width 2.5W; re-extension unresolved U8",
                                    })
                        interacted_since_h1.clear()
                        rebuild_zones(bid, "H1_CLOSE")

            # --- 15-second read-only position/account monitor ---
            if symbol and wall - last_position_refresh >= POSITION_REFRESH_SECONDS:
                last_position_refresh = wall
                snap = position_snapshot(symbol)
                key = snapshot_key(snap)
                if key != last_positions_key:
                    changed = last_positions_key is not None
                    last_positions_key = key
                    log_event("POSITION_CHANGED" if changed else "POSITION_SNAPSHOT", {
                        "positions": snap["positions"],
                        "pending_orders_count": snap["pending_orders_count"],
                        "balance": snap["balance"], "equity": snap["equity"],
                        "margin": snap["margin"], "margin_free": snap["margin_free"],
                        "note": "read-only monitor; service never modifies positions",
                    })

            # --- heartbeat state ---
            si = mt5.symbol_info(symbol) if symbol else None
            above, below = nearest_zones(zones, bid) if (zones and bid is not None) else (None, None)
            state = {
                "service": "bonzo-l2-observation-monitor",
                "mode": "OBSERVATION_ONLY",
                "pid": os.getpid(),
                "updated_at": now_iso(),
                "mt5": {
                    "connected": connected,
                    "terminal_trade_allowed": bool(ti.trade_allowed) if ti else None,
                    "last_error": mt5.last_error(),
                },
                "market": {
                    "symbol": symbol,
                    "bid": bid, "ask": ask,
                    "spread_points": int(si.spread) if si else None,
                    "tick_time": last_tick_time,
                    "stale_tick": stale_active,
                    "last_completed_candle": {"H1": last_h1_time, "M5": last_m5_time, "M1": last_m1_time},
                },
                "structure": structure,
                "zones_summary": {
                    "candidates": len(zones),
                    "activated": sum(1 for z in zones if z["activated"]),
                    "nearest_activated_above": above,
                    "nearest_activated_below": below,
                    "inside_now": [zid for zid, v in inside_state.items() if v],
                },
                "zones": zones,
                "opportunities_awaiting_confirmation": {
                    zid: {"state": st, "since_tick": inside_since.get(zid),
                          "extended": next((z["extended"] for z in zones if z["zone_id"] == zid), None)}
                    for zid, st in awaiting.items()
                },
                "positions_monitor": {
                    "refresh_interval_seconds": POSITION_REFRESH_SECONDS,
                    "last_refresh_wall": last_position_refresh,
                },
                "unresolved_register": ["U1_MSS_DEFINITION", "U2_CHoCH_DEFINITION", "U3_SL_BUFFER",
                                        "U4_TJL1_SELECTION", "U5_QML_LIFECYCLE", "U6_ZONE_MERGING",
                                        "U7_AOI_PARAMETERS", "U8_INVALIDATION_AND_SECONDARY"],
                "qml_status": "NONE_CERTIFIED_U5",
                "aoi_status": "NOT_COMPUTED_U7",
            }
            write_state(state)
        except Exception as exc:  # keep service alive; never trade blindly
            log_event("MONITOR_ERROR", {"error": repr(exc),
                                         "action": "continuing loop; no state assumptions made"})
        time.sleep(POLL_SECONDS)

    log_event("SERVICE_STOPPED", {"pid": os.getpid()})
    try:
        os.remove(PID_PATH)
    except OSError:
        pass
    mt5.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
