"""2-year validation: H1 structural lifecycle over ~2y (fresh fetch) merged with
existing execution-replay results (M1/M5 depth-limited by broker storage at
100k bars/TF: M1 ~102d, M5 ~16mo — a full 2y M1/M5 execution replay is not
possible from this terminal; see scope note in output)."""
import json
import os
import sys
from datetime import datetime, timedelta

import MetaTrader5 as mt5

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strategy import build_tjl2_candidates, apply_h1_close, select_tjl1_target  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))


def main():
    if not mt5.initialize():
        print("INIT FAILED", mt5.last_error(), flush=True)
        return 1
    si = mt5.symbol_info("XAUUSD")
    tick = float(si.trade_tick_size)
    d_to = datetime.now()
    d_from = d_to - timedelta(days=730)
    rates = mt5.copy_rates_range("XAUUSD", mt5.TIMEFRAME_H1, d_from, d_to)
    mt5.shutdown()
    h1 = [{"time": int(r["time"]), "o": float(r["open"]), "h": float(r["high"]),
           "l": float(r["low"]), "c": float(r["close"])} for r in rates]
    print(f"H1 bars: {len(h1)} from {datetime.fromtimestamp(h1[0]['time'])} to {datetime.fromtimestamp(h1[-1]['time'])}", flush=True)
    zones, hlabs, llabs = build_tjl2_candidates(h1, tick)
    stats = {"candidates": len(zones), "activated": 0, "returned_sweeps": 0, "excessive": 0,
             "invalidated": 0, "open_at_end": 0, "with_next_target_at_activation": 0}
    for z in zones:
        if not z["activated"]:
            continue
        stats["activated"] += 1
        if select_tjl1_target(z, hlabs, llabs, z["available_from"]) is not None:
            stats["with_next_target_at_activation"] += 1
        for c in h1:
            if c["time"] < z["available_from"]:
                continue
            interacted = c["h"] > z["zone_low"] and c["l"] < z["zone_high"]
            ev = apply_h1_close(z, c, interacted)
            if ev == "EXTENDED":
                stats["returned_sweeps"] += 1
            elif ev == "EXCESSIVE":
                stats["excessive"] += 1
            elif ev == "INVALIDATED":
                stats["invalidated"] += 1
                break
        if not z["invalidated"]:
            stats["open_at_end"] += 1
    exec_summary = {}
    for name in ("results_tjl2_nexttarget_sweep.json", "results_tjl2_nexttarget_boundary.json",
                 "results_aoi_v2loc.json"):
        p = os.path.join(BASE, "validation", name)
        if os.path.exists(p):
            d = json.load(open(p, encoding="utf-8"))
            exec_summary[name] = {"metrics": d["metrics"], "data": d["data"]}
    out = {
        "scope": "H1 structural lifecycle fresh over ~2y window. Execution replay windows are broker-depth limited (M1 ~102d from 2026-09-03, M5 from 2025-07-18; terminal storage cap 100k bars/TF verified). No candles fabricated.",
        "h1_window": {"bars": len(h1),
                      "from": datetime.fromtimestamp(h1[0]["time"]).isoformat(),
                      "to": datetime.fromtimestamp(h1[-1]["time"]).isoformat()},
        "h1_structural_2y": stats,
        "execution_replays_existing": exec_summary,
    }
    out_dir = os.path.join(BASE, "validation")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "results_2year.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
