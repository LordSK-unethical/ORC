"""BONZO L2 live service (Phases E-H). Python-first. Demo-only execution gate.

Execution is DOUBLE-GATED and fails closed:
  config.execution_enabled == true AND config.owner_approved == true
  AND account re-verified DEMO (trade_mode==0) at every validation.
Config flags were owner-approved 2026-12-14 (limits unchanged); the runtime
demo re-verification gate above always applies regardless of config.
order_check rehearsals run for eligible opportunities regardless; order_send
runs only when both gates pass. Uncertain submissions are reconciled against
the broker before any decision to resend (default: never blind-resend).

Strategy authority: docs/OWNER_STRATEGY_DECISIONS.md (see strategy.py).
"""

import json
import math
import os
import signal
import sys
import time
from datetime import datetime, timezone

import MetaTrader5 as mt5

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strategy import (  # noqa: E402
    StructureTracker, apply_h1_close, arbitration_key, atr_wilder,
    broker_distance_ok, build_aoi_zones, build_tjl2_candidates, calculate_volume,
    confirmation_timing_ok, dbscan_aoi, engulfing_direction, find_pivots,
    m5_engulfing_qualifies, merge_zones, qml_anchor_candidates,
    replay_invalidation, round_outward, select_tjl1_target, sl_buffer, sweep_sl_for_zone,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_DIR = os.path.join(BASE_DIR, "state")
LOG_DIR = os.path.join(BASE_DIR, "logs")
STATE_PATH = os.path.join(STATE_DIR, "state.json")
JOURNAL_PATH = os.path.join(LOG_DIR, "journal.jsonl")
EVENTS_PATH = os.path.join(LOG_DIR, "events.jsonl")
PID_PATH = os.path.join(BASE_DIR, "service.pid")
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
os.makedirs(STATE_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

STOP = False


def _stop(signum, frame):  # noqa: ARG001
    global STOP
    STOP = True


signal.signal(signal.SIGINT, _stop)
signal.signal(signal.SIGTERM, _stop)


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def journal(event, payload):
    rec = {"ts": now_iso(), "event": event, **payload}
    with open(JOURNAL_PATH, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
        fh.flush()
    with open(EVENTS_PATH, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
    print(f"[{rec['ts']}] {event}", flush=True)
    return rec


def write_state(state):
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, default=str)
    for attempt in range(10):
        try:
            os.replace(tmp, STATE_PATH)
            return
        except PermissionError:
            if attempt == 9:
                raise
            time.sleep(0.05)


def pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def load_config():
    with open(CONFIG_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def candles_from_rates(rates):
    return [{"time": int(r["time"]), "o": float(r["open"]), "h": float(r["high"]),
             "l": float(r["low"]), "c": float(r["close"])} for r in rates]


def completed(symbol, tf, count):
    r = mt5.copy_rates_from_pos(symbol, tf, 1, count)
    return candles_from_rates(r) if r is not None and len(r) else None


# ------------------------------ MT5 helpers ------------------------------

def verify_demo():
    ai = mt5.account_info()
    if ai is None:
        return False, None
    return ai.trade_mode == 0, ai  # 0=DEMO, 2=REAL


def choose_symbol(prefs):
    syms = mt5.symbols_get()
    names = [s.name for s in syms] if syms else []
    for want in prefs:
        if want in names:
            return want
    gold = [n for n in names if "XAU" in n.upper() or "GOLD" in n.upper()]
    return gold[0] if gold else None


def filling_type(symbol_info):
    fm = symbol_info.filling_mode
    for const, bit in ((mt5.ORDER_FILLING_FOK, 0), (mt5.ORDER_FILLING_IOC, 1), (mt5.ORDER_FILLING_RETURN, 2)):
        if fm & (1 << bit):
            return const
    return mt5.ORDER_FILLING_FOK


def daily_realized():
    """Today's realized P&L from deal history (read-only, best available)."""
    now = datetime.now()
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    try:
        deals = mt5.history_deals_get(start, now)
    except Exception:
        return 0.0
    if not deals:
        return 0.0
    return round(sum(float(d.profit) + float(d.swap) + float(d.commission) for d in deals), 2)


def deals_for_position(ticket):
    for kwargs in ({"position": ticket},):
        try:
            deals = mt5.history_deals_get(**kwargs)
            if deals:
                return deals
        except Exception:
            pass
    try:
        now = datetime.now()
        deals = mt5.history_deals_get(now.replace(hour=0, minute=0, second=0), now + _td(days=1))
        return [d for d in (deals or []) if getattr(d, "position_id", None) == ticket]
    except Exception:
        return []


import datetime as _dtmod  # noqa: E402


def _td(**kw):
    return _dtmod.timedelta(**kw)


DEAL_REASONS = {0: "CLIENT", 1: "MOBILE", 2: "WEB", 3: "EXPERT", 4: "SL", 5: "TP",
                6: "STOP_OUT", 7: "ROLLOVER", 8: "VOTING", 9: "COMPOUNDING",
                10: "CORPORATE", 11: "EXTERNAL", 12: "REVERSE", 13: "RESTORED",
                14: "INTERNAL", 15: "SLMARGIN", 16: "TPMARGIN"}


def positions_snapshot(symbol):
    ai = mt5.account_info()
    positions = mt5.positions_get() or []
    tick = mt5.symbol_info_tick(symbol) if symbol else None
    out = []
    for p in positions:
        cur = None
        if tick:
            cur = float(tick.bid if p.type == 0 else tick.ask)
        out.append({
            "ticket": int(p.ticket), "symbol": p.symbol,
            "direction": "BUY" if p.type == 0 else "SELL",
            "volume": float(p.volume), "price_open": float(p.price_open),
            "current_price": cur, "sl": float(p.sl), "tp": float(p.tp),
            "profit": float(p.profit), "swap": float(p.swap),
            "magic": int(p.magic), "comment": p.comment,
            "net_best_available": round(float(p.profit) + float(p.swap), 2),
        })
    return {"balance": float(ai.balance) if ai else None,
            "equity": float(ai.equity) if ai else None,
            "margin_free": float(ai.margin_free) if ai else None,
            "margin": float(ai.margin) if ai else None,
            "positions": out, "daily_realized": daily_realized()}


def recover_executed_ids():
    ids = set()
    if os.path.exists(JOURNAL_PATH):
        with open(JOURNAL_PATH, encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except Exception:
                    continue
                if rec.get("event") == "EXECUTION_REQUEST" and rec.get("opportunity_id"):
                    ids.add(rec["opportunity_id"])
    return ids


# --------------------------------- main ----------------------------------

def main():
    if os.path.exists(PID_PATH):
        try:
            old = int(open(PID_PATH).read().strip())
            if pid_alive(old) and old != os.getpid():
                print(f"Service already running (pid {old}); exiting.")
                return 1
        except (ValueError, OSError):
            pass
    with open(PID_PATH, "w") as fh:
        fh.write(str(os.getpid()))

    cfg = load_config()
    risk_cfg = cfg.get("risk", {})
    execution_armed = bool(cfg.get("execution_enabled")) and bool(cfg.get("owner_approved"))
    journal("SERVICE_STARTED", {"pid": os.getpid(), "config_status": cfg.get("status"),
                                "execution_armed_config": execution_armed})
    if not mt5.initialize():
        journal("MT5_CONNECT_FAILED", {"error": mt5.last_error()})
        return 1
    demo_ok, ai = verify_demo()
    symbol = choose_symbol(cfg.get("symbol_preference", ["XAUUSD"]))
    if symbol:
        mt5.symbol_select(symbol, True)
    si = mt5.symbol_info(symbol) if symbol else None
    tick_size = float(si.trade_tick_size) if si else 0.01
    journal("ACCOUNT_VERIFIED", {
        "demo": demo_ok, "mode": int(ai.trade_mode) if ai else None,
        "currency": ai.currency if ai else None, "server": ai.server if ai else None,
        "execution_gate": "ARMED" if (execution_armed and demo_ok) else "DISABLED",
        "reason": ("config not approved/enabled" if not execution_armed else
                   ("LIVE ACCOUNT - execution permanently refused" if not demo_ok else "armed")),
    })
    if not demo_ok:
        journal("CRITICAL_LIVE_ACCOUNT", {"action": "execution refused; observation only"})
        execution_armed = False

    executed_ids = recover_executed_ids()
    if executed_ids:
        journal("RECOVERY_EXECUTED_IDS_LOADED", {"count": len(executed_ids)})
    # Sweep/lifecycle persistence: previous heartbeat carries zone sweep state.
    disk_zones = {}
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, encoding="utf-8") as fh:
                disk_zones = {z["zone_id"]: z for z in json.load(fh).get("zones", [])}
        except Exception:
            disk_zones = {}
    if disk_zones:
        journal("RECOVERY_SWEEP_STATE_LOADED", {"zones": len(disk_zones)})

    zones = []
    merged_zones = []
    h1_tracker = StructureTracker(1, 1, tick_size, "H1")
    m1_tracker = StructureTracker(2, 2, tick_size, "M1")
    inside_state, proximity_state = {}, {}
    awaiting = {}          # zone_id -> opp dict
    interacted_since_h1 = set()
    last_h1_time = last_m5_time = last_m1_time = None
    last_tick_time, last_tick_wall, stale_active = None, time.time(), False
    disconnected_active = False
    last_pos_refresh, last_pos_key = 0.0, None
    known_position_tickets = {}
    aoi_summary = {"status": "NOT_COMPUTED"}

    def zone_by_id(zid):
        return next((z for z in zones if z["zone_id"] == zid), None) or \
               next((z for z in aoi_zones if z["zone_id"] == zid), None)

    aoi_zones = []

    def rebuild_zones(reason):
        nonlocal zones, merged_zones, last_h1_time, aoi_zones
        h1 = completed(symbol, mt5.TIMEFRAME_H1, cfg["lookbacks"]["H1"])
        if not h1:
            return
        old = {z["zone_id"]: z for z in zones}
        new_zones, hlabs, llabs = build_tjl2_candidates(h1, tick_size)
        replay_invalidation(new_zones, h1)  # U8-A historical closes (auditor defect 1)
        carry_fields = ("extended", "sweep_time", "eff_low", "eff_high", "invalidated",
                        "invalidation_time", "sweep_state", "sweep_extreme",
                        "sweep_start_time", "sweep_return_time")
        for z in new_zones:
            o = disk_zones.get(z["zone_id"])  # persisted sweep state survives restart
            if o:
                for k in carry_fields:
                    if k in o:
                        z[k] = o[k]
            o = old.get(z["zone_id"])  # in-memory live state is newest
            if o:
                for k in carry_fields:
                    if k in o:
                        z[k] = o[k]
        zones = new_zones
        merged_zones = merge_zones(zones)
        # AOI zones (U10 tradable family when enabled; ATR lookback proposed R2)
        try:
            m5 = completed(symbol, mt5.TIMEFRAME_M5, cfg["lookbacks"]["M5"])
            if m5:
                a = cfg.get("aoi", {})
                avail = h1[-1]["time"] + 3600
                new_aoi, clusters, noise = build_aoi_zones(
                    m5, h1, tick_size, avail, atr_wilder(m5, int(a.get("atr_period", 14))),
                    min_points=int(a.get("min_points_tradable", 2)), purity=float(a.get("purity", 0.5)),
                    ref_price=h1[-1]["c"])
                aoi_zones = new_aoi if cfg.get("aoi_trading_enabled") else []
                aoi_summary.update({"status": "COMPUTED_INITIAL_CONFIG", "clusters": len(clusters),
                                    "noise_points": len(noise), "clusters_detail": clusters[:10],
                                    "tradable_zones": len(aoi_zones),
                                    "role": "CONTEXTUAL_AND_TRADABLE_U10" if cfg.get("aoi_trading_enabled") else "CONTEXTUAL_ONLY"})
                journal("AOI_ZONE_REGISTER_BUILT", {"reason": reason, "zones": len(aoi_zones),
                                                    "clusters": len(clusters), "available_from": avail})
        except Exception as exc:
            aoi_summary.update({"status": "ERROR", "error": repr(exc)})
        journal("ZONE_REGISTER_BUILT", {
            "reason": reason, "candidates": len(zones),
            "activated": sum(1 for z in zones if z["activated"]),
            "invalidated": sum(1 for z in zones if z["invalidated"]),
            "extended": sum(1 for z in zones if z["extended"]),
            "merged_groups": len(merged_zones),
            "qml_status": "NONEXECUTABLE_R1",
        })

    def compute_aoi_atr():
        m5 = completed(symbol, mt5.TIMEFRAME_M5, 100)
        return atr_wilder(m5, int(cfg.get("aoi", {}).get("atr_period", 14))) if m5 else None

    def validate_and_maybe_execute(opp, confirmation):
        """Phase F eligibility (section 5.1 checklist). Returns decision string."""
        zid = opp["zone_id"]
        z = zone_by_id(zid)
        checks = {}
        demo_now, ai_now = verify_demo()
        tick = mt5.symbol_info_tick(symbol)
        si_now = mt5.symbol_info(symbol)
        reasons = []
        checks["demo_account"] = demo_now
        if not demo_now:
            reasons.append("NOT_DEMO_ACCOUNT")
        checks["zone_activated"] = bool(z and z["activated"])
        checks["zone_valid_not_invalidated"] = bool(z and not z["invalidated"])
        checks["strict_interior_episode"] = opp.get("entry_time") is not None
        checks["confirmation_present"] = confirmation is not None
        checks["confirmation_direction"] = bool(confirmation and confirmation["direction"] == z["direction"]) if z else False
        if z and z["extended"] and confirmation and confirmation["timeframe"] == "M1":
            checks["extended_m5_only"] = False
            reasons.append("EXTENDED_ZONE_M1_ONLY_INSUFFICIENT")
        else:
            checks["extended_m5_only"] = True
        # TJL2 target: next structural TJL1 beyond zone (U11); AOI/QML: predecessor (U4)
        tp_basis = "PREDECESSOR"
        if z and z["family"] == "TJL2":
            tp_price = select_tjl1_target(z, h1_tracker.swing_highs, h1_tracker.swing_lows, opp["entry_time"])
            tp_basis = "NEXT_BEYOND_ZONE"
        else:
            tp_price = z["predecessor_tjl1"] if z else None
        checks["tjl1_known"] = tp_price is not None
        h1_for_atr = completed(symbol, mt5.TIMEFRAME_H1, 100)
        atr14 = atr_wilder(h1_for_atr, 14) if h1_for_atr else None
        spread_price = (float(tick.ask) - float(tick.bid)) if tick else None
        buf = sl_buffer(spread_price, atr14) if spread_price is not None else None
        sl_price = None
        entry_price = None
        sl_basis, sl_reason = "UNAVAILABLE", "NOT_CALCULATED"
        if z and buf is not None:
            sl_price, sl_basis, sl_reason = sweep_sl_for_zone(z, buf, tick_size)
            entry_price = (float(tick.ask) if z["direction"] == "BUY" else float(tick.bid)) if tick else None
        checks["sweep_setup_ok"] = sl_reason == "OK"
        checks["sl_calculable"] = sl_price is not None and entry_price is not None and (
            (z["direction"] == "BUY" and sl_price < entry_price) or
            (z["direction"] == "SELL" and sl_price > entry_price)) if z else False
        checks["tp_calculable"] = tp_price is not None and entry_price is not None and (
            (z["direction"] == "BUY" and tp_price > entry_price) or
            (z["direction"] == "SELL" and tp_price < entry_price)) if z else False
        spread_points = int(si_now.spread) if si_now else 10 ** 9
        checks["spread_ok"] = spread_points <= int(risk_cfg.get("max_spread_points", 30))
        checks["symbol_tradeable"] = bool(si_now and si_now.trade_mode == 4 and tick)
        checks["not_already_executed"] = zid not in executed_ids
        open_positions = mt5.positions_get() or []
        checks["max_positions_ok"] = len(open_positions) < int(risk_cfg.get("max_positions", 1))
        # broker stop distance (never adjust SL to fit)
        stops_level_price = float(si_now.trade_stops_level) * float(si_now.point) if si_now else 0.0
        checks["broker_stop_distance_ok"] = broker_distance_ok(entry_price, sl_price, tp_price, stops_level_price)
        # volume / risk
        volume, vol_reason = None, "NOT_CALCULATED"
        if checks["sl_calculable"]:
            risk_money = (float(ai_now.balance) if ai_now else 0.0) * float(risk_cfg.get("risk_per_trade_pct", 1.0)) / 100.0
            sl_dist = abs(entry_price - sl_price)
            volume, vol_reason = calculate_volume(
                risk_money, sl_dist, float(si_now.trade_tick_size), float(si_now.trade_tick_value),
                float(si_now.volume_min), float(si_now.volume_max), float(si_now.volume_step),
                float(risk_cfg.get("max_volume", 0.10)))
        checks["volume_valid"] = volume is not None
        # daily loss + exposure
        daily = daily_realized()
        daily_limit = float(ai_now.balance) * float(risk_cfg.get("max_daily_loss_pct", 3.0)) / 100.0 if ai_now else 0.0
        checks["daily_loss_ok"] = daily > -daily_limit if daily_limit > 0 else True
        exposure = 0.0
        for p in open_positions:
            if p.sl:
                exposure += abs(float(p.price_open) - float(p.sl)) / float(si_now.trade_tick_size) * \
                    float(si_now.trade_tick_value) * float(p.volume)
        new_risk = 0.0
        if volume and checks["sl_calculable"]:
            new_risk = abs(entry_price - sl_price) / float(si_now.trade_tick_size) * \
                float(si_now.trade_tick_value) * volume
        exposure_limit = float(ai_now.balance) * float(risk_cfg.get("max_total_exposure_pct", 2.0)) / 100.0 if ai_now else 0.0
        checks["exposure_ok"] = (exposure + new_risk) <= exposure_limit if exposure_limit > 0 else True

        for k, ok in checks.items():
            if not ok and k not in ("extended_m5_only", "sweep_setup_ok"):
                reasons.append(k.upper())
        if sl_reason != "OK":
            reasons.append(sl_reason)
        if sl_basis == "SWEEP_EXTREME":
            journal("SL_CALCULATION", {"opportunity_id": zid, "zone_id": zid,
                                       "basis": sl_basis, "sweep_extreme": z.get("sweep_extreme"),
                                       "sweep_return_time": z.get("sweep_return_time"),
                                       "buffer": buf, "atr14_h1": atr14, "spread_price": spread_price,
                                       "sl": sl_price, "direction": z["direction"]})
        eligible = not reasons
        payload = {"opportunity_id": zid, "zone_id": zid, "family": z["family"] if z else None,
                   "direction": z["direction"] if z else None, "confirmation": confirmation,
                   "checks": checks, "reasons": reasons,
                   "entry_price": entry_price, "sl": sl_price, "tp": tp_price,
                   "sl_basis": sl_basis, "sl_reason": sl_reason, "tp_basis": tp_basis,
                   "sweep_state": z.get("sweep_state") if z else None,
                   "sweep_extreme": z.get("sweep_extreme") if z else None,
                   "buffer": buf, "atr14_h1": atr14, "spread_price": spread_price,
                   "volume": volume, "volume_reason": vol_reason,
                   "daily_realized": daily, "open_exposure": round(exposure, 2),
                   "decision": "ELIGIBLE" if eligible else "REJECTED"}
        journal("ELIGIBILITY_CHECK", payload)
        opp["decided"] = True
        if not eligible:
            return "REJECTED"
        # order_check rehearsal (always; never sends)
        req = {"action": mt5.TRADE_ACTION_DEAL, "symbol": symbol, "volume": float(volume),
               "type": mt5.ORDER_TYPE_BUY if z["direction"] == "BUY" else mt5.ORDER_TYPE_SELL,
               "price": entry_price, "sl": float(sl_price), "tp": float(tp_price),
               "magic": int(cfg.get("magic", 261214)), "comment": f"BONZO-{zid}"[:31],
               "type_time": mt5.ORDER_TIME_GTC, "type_filling": filling_type(si_now)}
        chk = mt5.order_check(req)
        journal("ORDER_CHECK_REHEARSAL", {"opportunity_id": zid,
                                          "retcode": int(chk.retcode) if chk else None,
                                          "comment": chk.comment if chk else None,
                                          "margin": float(chk.margin) if chk else None})
        if chk is None or int(chk.retcode) not in (0, 10009):
            journal("ORDER_CHECK_REJECTED", {"opportunity_id": zid,
                                             "reason": "broker rehearsal failed; no send attempted"})
            return "REJECTED_ORDER_CHECK"
        demo_now2, _ = verify_demo()
        if not (execution_armed and demo_now2):
            journal("READY_NOT_EXECUTED", {"opportunity_id": zid,
                                           "reason": "CONFIG_DISABLED_OR_NOT_DEMO",
                                           "execution_armed": execution_armed})
            return "READY_NOT_EXECUTED"
        # --- execution (gated) ---
        executed_ids.add(zid)
        journal("EXECUTION_REQUEST", {"opportunity_id": zid, "request": req})
        result = mt5.order_send(req)
        if result is None:
            journal("EXECUTION_UNCERTAIN", {"opportunity_id": zid, "error": mt5.last_error(),
                                            "action": "reconcile broker state; NO blind resend"})
            found = reconcile_fill(zid, req)
            if found:
                journal("FILL_RECONCILED_AFTER_UNCERTAIN", {"opportunity_id": zid, "position": found})
                return "EXECUTED"
            return "UNCERTAIN"
        journal("EXECUTION_RESPONSE", {"opportunity_id": zid, "retcode": int(result.retcode),
                                       "deal": int(result.deal), "order": int(result.order),
                                       "price": float(result.price), "comment": result.comment})
        found = reconcile_fill(zid, req, result)
        if found:
            journal("FILL_RECONCILED", {"opportunity_id": zid, "position": found})
            return "EXECUTED"
        journal("EXECUTION_UNCERTAIN", {"opportunity_id": zid,
                                        "action": "no broker position reconciled; NO blind resend; manual review"})
        return "UNCERTAIN"

    def reconcile_fill(zid, req, result=None):
        deadline = time.time() + 5.0
        while time.time() < deadline:
            for p in (mt5.positions_get() or []):
                if int(p.magic) == int(req["magic"]) and p.comment == req["comment"]:
                    return {"ticket": int(p.ticket), "volume": float(p.volume),
                            "price_open": float(p.price_open), "sl": float(p.sl), "tp": float(p.tp)}
            time.sleep(0.5)
        return None

    def rebuild_trackers():
        """Fresh tracker rebuild from completed history (startup + reconnect).

        Prevents gap bars being treated as adjacent after outages (auditor
        defect 6). Events during catch-up are suppressed.
        """
        nonlocal h1_tracker, m1_tracker, last_h1_time, last_m1_time
        h1_tracker = StructureTracker(1, 1, tick_size, "H1")
        m1_tracker = StructureTracker(2, 2, tick_size, "M1")
        h1_hist = completed(symbol, mt5.TIMEFRAME_H1, cfg["lookbacks"]["H1"])
        if h1_hist:
            for c in h1_hist:
                h1_tracker.feed(c)
            last_h1_time = h1_hist[-1]["time"]
        m1_hist = completed(symbol, mt5.TIMEFRAME_M1, cfg["lookbacks"]["M1"])
        if m1_hist:
            for c in m1_hist:
                m1_tracker.feed(c)
            last_m1_time = m1_hist[-1]["time"]

    # startup catch-up: trackers + zones (events suppressed)
    if symbol:
        rebuild_trackers()
        rebuild_zones("initial")
        snap0 = positions_snapshot(symbol)
        journal("POSITION_SNAPSHOT", snap0)
        for p in snap0["positions"]:
            known_position_tickets[p["ticket"]] = p
            journal("POSITION_ADOPTED_MONITORED", {"ticket": p["ticket"],
                                                   "note": "reconciled on startup; never modified by service"})

    bid = ask = None
    prev_bid = None
    while not STOP:
        try:
            ti = mt5.terminal_info()
            connected = bool(ti and ti.connected)
            if not connected:
                if not disconnected_active:
                    journal("MT5_DISCONNECTED", {"action": "no new decisions from stale data; reconnecting"})
                    disconnected_active = True
                if mt5.initialize():
                    if symbol:
                        mt5.symbol_select(symbol, True)
                    inside_state.clear(); proximity_state.clear()
                    last_pos_key = None; last_pos_refresh = 0.0
                    rebuild_trackers()
                    rebuild_zones("reconnect")
                    journal("MT5_RECONNECTED", {"action": "trackers/zones rebuilt from completed candles; broker state reconciled before resuming"})
                    disconnected_active = False
                else:
                    time.sleep(10.0)
                    continue
            tick = mt5.symbol_info_tick(symbol) if symbol else None
            if tick:
                bid, ask = float(tick.bid), float(tick.ask)
                tt = int(tick.time)
                if tt != last_tick_time:
                    last_tick_time = tt; last_tick_wall = time.time()
                    if stale_active:
                        stale_active = False
                        journal("TICK_FEED_RECOVERED", {"tick_time": tt})
                elif time.time() - last_tick_wall > 30.0 and not stale_active:
                    stale_active = True
                    journal("STALE_TICK", {"last_tick_time": last_tick_time})
                approaching_prev = prev_bid
                prev_bid = bid
                if (zones or aoi_zones) and bid is not None:
                    active = [z for z in zones if z["activated"] and not z["invalidated"]] + \
                             (aoi_zones if cfg.get("aoi_trading_enabled") else [])
                    above = sorted([z for z in active if z["eff_low"] > bid], key=lambda z: z["eff_low"])
                    below = sorted([z for z in active if z["eff_high"] < bid], key=lambda z: -z["eff_high"])
                    for z in [x for x in (above[0] if above else None, below[0] if below else None) if x]:
                        dist = (z["eff_low"] - bid) if bid < z["eff_low"] else (bid - z["eff_high"])
                        if dist <= 5.0 and not proximity_state.get(z["zone_id"]):
                            proximity_state[z["zone_id"]] = True
                            journal("ZONE_PROXIMITY", {"zone_id": z["zone_id"], "direction": z["direction"],
                                                       "bid": bid, "distance": round(dist, 2), "extended": z["extended"]})
                        elif dist > 7.5:
                            proximity_state[z["zone_id"]] = False
                    for z in active:
                        zid = z["zone_id"]
                        inside = z["eff_low"] < bid < z["eff_high"]
                        was = inside_state.get(zid, False)
                        if inside and not was:
                            inside_state[zid] = True
                            interacted_since_h1.add(zid)
                            if z["family"] == "AOI":
                                # Location rule: overhead cluster = SELL only, underneath = BUY only,
                                # judged by approach side at entry (owner correction).
                                approach = None
                                if approaching_prev is not None and approaching_prev <= z["eff_low"]:
                                    approach = "BELOW"
                                elif approaching_prev is not None and approaching_prev >= z["eff_high"]:
                                    approach = "ABOVE"
                                want = "SELL" if approach == "BELOW" else ("BUY" if approach == "ABOVE" else None)
                                if want != z["direction"]:
                                    journal("AOI_DIRECTION_MISMATCH_SKIP", {
                                        "zone_id": zid, "zone_direction": z["direction"],
                                        "approach": approach, "bid": bid, "prev_bid": approaching_prev,
                                        "note": "BUY AOI only underneath/approached from above; SELL only overhead/approached from below"})
                                    continue
                            if zid not in awaiting and zid not in executed_ids:
                                awaiting[zid] = {"zone_id": zid, "entry_time": tt, "entry_bid": bid,
                                                 "state": "AWAITING_CONFIRMATION", "decided": False,
                                                 "aoi_m1": False, "aoi_m5": False,
                                                 "aoi_m1_conf": None, "aoi_m5_conf": None}
                                journal("ZONE_ENTRY_DETECTED", {
                                    "zone_id": zid, "family": z["family"], "direction": z["direction"],
                                    "zone": [z["eff_low"], z["eff_high"]], "extended": z["extended"],
                                    "bid": bid, "tick_time": tt, "state": "AWAITING_CONFIRMATION"})
                        elif was and not inside:
                            inside_state[zid] = False
                            if zid in awaiting and not awaiting[zid].get("decided"):
                                journal("ZONE_EXIT_DETECTED", {"zone_id": zid, "bid": bid,
                                                               "note": "episode ended before confirmation"})
                                awaiting.pop(zid, None)

            # candle closes
            if symbol:
                m1_now = completed(symbol, mt5.TIMEFRAME_M1, 1)
                if m1_now and m1_now[-1]["time"] != last_m1_time:
                    last_m1_time = m1_now[-1]["time"]
                    events = m1_tracker.feed(m1_now[-1])
                    # M1 overlap interaction tracking for D03
                    for z in zones:
                        if z["activated"] and not z["invalidated"] and \
                           m1_now[-1]["l"] < z["eff_high"] and m1_now[-1]["h"] > z["eff_low"]:
                            interacted_since_h1.add(z["zone_id"])
                    # U2 unclassified breaks are recorded, never confirmations.
                    for ev in events:
                        if ev["type"] == "UNCLASSIFIED_BREAK":
                            journal("UNCLASSIFIED_STRUCTURAL_BREAK", {
                                "timeframe": "M1", "direction": ev["direction"],
                                "candle_time": ev["candle_time"], "broken_pivot": ev["broken_pivot"],
                                "reason": ev.get("reason")})
                    # Collect qualifying candidates, then apply U8-E arbitration order.
                    candidates = []
                    for ev in events:
                        if ev["type"] not in ("MSS", "CHoCH"):
                            continue
                        for zid in list(awaiting):
                            opp = awaiting[zid]
                            if opp.get("decided"):
                                continue
                            z = zone_by_id(zid)
                            if not z or ev["direction"] != z["direction"]:
                                continue
                            if ev["candle_time"] + 60 < opp["entry_time"]:
                                continue
                            conf = {"timeframe": "M1", "type": ev["type"], "direction": ev["direction"],
                                    "candle_time": ev["candle_time"], "broken_pivot": ev["broken_pivot"],
                                    "body_pct": ev["body_pct"]}
                            if z.get("sweep_state") == "EXCESSIVE":
                                journal("SWEEP_SETUP_INVALIDATED", {"zone_id": zid, "confirmation": conf,
                                                                   "note": "excessive sweep; never executable via later confirmation"})
                                awaiting.pop(zid, None)
                                continue
                            if not confirmation_timing_ok(z, ev["candle_time"] + 60):
                                journal("CONFIRMATION_BEFORE_SWEEP_RETURN_REJECTED", {
                                    "zone_id": zid, "confirmation": conf,
                                    "sweep_state": z.get("sweep_state"),
                                    "note": "confirmation must follow sweep return; not retroactively accepted"})
                                continue
                            if z["extended"]:
                                journal("CONFIRMATION_M1_RECORDED_NOT_QUALIFYING_EXTENDED", {
                                    "zone_id": zid, "confirmation": conf,
                                    "note": "extended TJL2 requires M5 engulfing (U8-B/section 7.6)"})
                                continue
                            if z["family"] == "AOI" and cfg.get("aoi", {}).get("confirm_mode") == "dual":
                                opp["aoi_m1"] = True; opp["aoi_m1_conf"] = conf
                                journal("AOI_CONFIRMATION_PARTIAL", {"zone_id": zid, "leg": "M1",
                                                                     "confirmation": conf,
                                                                     "note": "U10 dual AOI requires M5 engulfing leg too"})
                                if not opp.get("aoi_m5"):
                                    continue
                                conf = {"timeframe": "DUAL", "type": "M1+M5", "direction": conf["direction"],
                                        "m1": opp["aoi_m1_conf"], "m5": opp["aoi_m5_conf"]}
                            key = arbitration_key(ev["candle_time"] + 60, ev["candle_time"] + 60,
                                                  z["activation_time"] or 0, z["origin_time"], zid)
                            candidates.append((key, zid, opp, conf))
                    seen_zones = set()
                    executed_direction = None
                    for _key, zid, opp, conf in sorted(candidates, key=lambda x: x[0]):
                        if zid in seen_zones or zid not in awaiting:
                            continue
                        seen_zones.add(zid)
                        if executed_direction is not None and conf["direction"] != executed_direction:
                            journal("ARBITRATION_SKIPPED_OPPOSING", {"zone_id": zid,
                                                                     "note": "U8-F: opposite-direction opportunity from same event batch must not both execute"})
                            awaiting.pop(zid, None)
                            continue
                        journal("CONFIRMATION_DETECTED", {"zone_id": zid, "confirmation": conf,
                                                          "arbitration_key": list(_key)})
                        decision = validate_and_maybe_execute(opp, conf)
                        if decision == "EXECUTED":
                            executed_direction = conf["direction"]
                        awaiting.pop(zid, None)
                m5_now = completed(symbol, mt5.TIMEFRAME_M5, 2)
                if m5_now and len(m5_now) >= 2 and m5_now[-1]["time"] != last_m5_time:
                    is_first = last_m5_time is None
                    last_m5_time = m5_now[-1]["time"]
                    if not is_first:
                        d = engulfing_direction(m5_now[-2], m5_now[-1])
                        if d:
                            for zid in list(awaiting):
                                opp = awaiting[zid]
                                if opp.get("decided"):
                                    continue
                                z = zone_by_id(zid)
                                if not z or d != z["direction"] or z["family"] not in ("TJL2", "AOI"):
                                    continue
                                if m5_now[-1]["time"] + 300 < opp["entry_time"]:
                                    continue
                                qualifies, ov = m5_engulfing_qualifies(m5_now[-1], z)
                                conf = {"timeframe": "M5", "type": "ENGULFING", "direction": d,
                                        "candle_time": m5_now[-1]["time"], "overlap": ov,
                                        "qualifies_zone_span_rule": qualifies}
                                journal("CONFIRMATION_CANDIDATE_M5", {"zone_id": zid, "confirmation": conf})
                                if z.get("sweep_state") == "EXCESSIVE":
                                    journal("SWEEP_SETUP_INVALIDATED", {"zone_id": zid,
                                                                       "note": "excessive sweep; never executable"})
                                    awaiting.pop(zid, None)
                                    continue
                                if not confirmation_timing_ok(z, m5_now[-1]["time"] + 300):
                                    journal("CONFIRMATION_BEFORE_SWEEP_RETURN_REJECTED", {
                                        "zone_id": zid, "confirmation": conf,
                                        "sweep_state": z.get("sweep_state")})
                                    continue
                                if qualifies:
                                    if z["family"] == "AOI" and cfg.get("aoi", {}).get("confirm_mode") == "dual":
                                        opp["aoi_m5"] = True; opp["aoi_m5_conf"] = conf
                                        journal("AOI_CONFIRMATION_PARTIAL", {"zone_id": zid, "leg": "M5",
                                                                             "confirmation": conf,
                                                                             "note": "U10 dual AOI requires M1 leg too"})
                                        if not opp.get("aoi_m1"):
                                            continue
                                        conf = {"timeframe": "DUAL", "type": "M1+M5", "direction": d,
                                                "m1": opp["aoi_m1_conf"], "m5": opp["aoi_m5_conf"]}
                                    validate_and_maybe_execute(opp, conf)
                                    awaiting.pop(zid, None)
                h1_now = completed(symbol, mt5.TIMEFRAME_H1, 1)
                if h1_now and h1_now[-1]["time"] != last_h1_time:
                    is_first = last_h1_time is None
                    last_h1_time = h1_now[-1]["time"]
                    h1_tracker.feed(h1_now[-1])
                    if not is_first:
                        for z in zones:
                            prev_extreme = z.get("sweep_extreme")
                            ev = apply_h1_close(z, h1_now[-1], z["zone_id"] in interacted_since_h1)
                            if ev == "SWEEPING":
                                journal("SWEEP_DETECTED" if prev_extreme is None else "SWEEP_EXTREME_UPDATED", {
                                    "zone_id": z["zone_id"], "direction": z["direction"],
                                    "sweep_start_time": z.get("sweep_start_time"),
                                    "sweep_extreme": z.get("sweep_extreme"),
                                    "original": [z["zone_low"], z["zone_high"]],
                                    "permitted_boundary": z["zone_low"] - 1.5 * z["width"] if z["direction"] == "BUY"
                                                          else z["zone_high"] + 1.5 * z["width"],
                                    "note": "sweep in progress; confirmation not yet qualifying"})
                            elif ev == "EXTENDED":
                                journal("SWEEP_RETURNED", {"zone_id": z["zone_id"], "direction": z["direction"],
                                                           "sweep_extreme": z.get("sweep_extreme"),
                                                           "sweep_start_time": z.get("sweep_start_time"),
                                                           "return_time": z.get("sweep_return_time"),
                                                           "original": [z["zone_low"], z["zone_high"]],
                                                           "effective": [z["eff_low"], z["eff_high"]],
                                                           "note": "D03 extension certified; extreme frozen; SL basis = sweep extreme"})
                            elif ev == "EXCESSIVE":
                                journal("SWEEP_EXCESSIVE_INVALID", {"zone_id": z["zone_id"], "direction": z["direction"],
                                                                    "sweep_extreme": z.get("sweep_extreme"),
                                                                    "original": [z["zone_low"], z["zone_high"]],
                                                                    "note": "exceeded permitted 2.5x boundary; setup never executable"})
                                if z["zone_id"] in awaiting:
                                    journal("SWEEP_SETUP_INVALIDATED", {"zone_id": z["zone_id"]})
                                    awaiting.pop(z["zone_id"], None)
                            elif ev == "INVALIDATED":
                                journal("ZONE_INVALIDATED", {"zone_id": z["zone_id"], "direction": z["direction"],
                                                            "effective": [z["eff_low"], z["eff_high"]],
                                                            "original": [z["zone_low"], z["zone_high"]]})
                                if z["zone_id"] in awaiting:
                                    journal("OPPORTUNITY_DEAD_INVALIDATED", {"zone_id": z["zone_id"]})
                                    awaiting.pop(z["zone_id"], None)
                        interacted_since_h1.clear()
                        rebuild_zones("H1_CLOSE")

            # 15s position monitor (read-only; never modifies)
            wall = time.time()
            if wall - last_pos_refresh >= float(cfg.get("position_refresh_seconds", 15)):
                last_pos_refresh = wall
                snap = positions_snapshot(symbol)
                key = json.dumps(snap["positions"], sort_keys=True, default=str)
                current = {p["ticket"]: p for p in snap["positions"]}
                for tkt, p in current.items():
                    prev = known_position_tickets.get(tkt)
                    if prev is None:
                        journal("POSITION_OPENED", p)
                    elif prev != p:
                        journal("POSITION_CHANGED", {"ticket": tkt, "before": prev, "after": p})
                    if p["sl"] == 0 and int(p["magic"]) == int(cfg.get("magic", 261214)):
                        journal("CRITICAL_POSITION_WITHOUT_SL", {"ticket": tkt})
                for tkt in set(known_position_tickets) - set(current):
                    deals = deals_for_position(tkt)
                    exit_deal = None
                    for d in deals:
                        if getattr(d, "entry", 0) == 1:  # OUT deal
                            exit_deal = {"price": float(d.price), "profit": float(d.profit),
                                         "swap": float(d.swap), "commission": float(d.commission),
                                         "reason": DEAL_REASONS.get(int(d.reason), str(d.reason)),
                                         "time": int(d.time)}
                    journal("POSITION_CLOSED", {"ticket": tkt, "exit": exit_deal,
                                                 "realized_net": (round(exit_deal["profit"] + exit_deal["swap"] +
                                                                      exit_deal["commission"], 2) if exit_deal else None)})
                known_position_tickets = current
                if key != last_pos_key:
                    last_pos_key = key
                    journal("POSITION_SNAPSHOT", snap)
                write_state({
                    "service": "bonzo-l2-live", "pid": os.getpid(), "updated_at": now_iso(),
                    "execution_armed": execution_armed, "config_status": cfg.get("status"),
                    "mt5_connected": connected,
                    "market": {"symbol": symbol, "bid": bid, "ask": ask, "tick_time": last_tick_time,
                               "stale": stale_active},
                    "h1_context": {"trend": h1_tracker.trend,
                                   "last_swing_highs": h1_tracker.swing_highs[-4:],
                                   "last_swing_lows": h1_tracker.swing_lows[-4:]},
                    "zones_summary": {"candidates": len(zones),
                                      "activated": sum(1 for z in zones if z["activated"] and not z["invalidated"]),
                                      "merged_groups": len(merged_zones),
                                      "inside_now": [k for k, v in inside_state.items() if v]},
                    "zones": zones, "aoi_zones": aoi_zones,
                    "awaiting_confirmation": {k: {"entry_time": v["entry_time"]} for k, v in awaiting.items()},
                    "aoi": aoi_summary,
                    "positions": snap["positions"], "daily_realized": snap["daily_realized"],
                    "executed_ids": sorted(executed_ids),
                })
        except Exception as exc:
            journal("MONITOR_ERROR", {"error": repr(exc)})
        time.sleep(float(cfg.get("poll_seconds", 0.5)))

    journal("SERVICE_STOPPED", {"pid": os.getpid()})
    try:
        os.remove(PID_PATH)
    except OSError:
        pass
    mt5.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
