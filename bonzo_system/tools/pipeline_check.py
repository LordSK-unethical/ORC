"""Broker pipeline rehearsal: mt5.order_check ONLY (never sends an order).

Builds a hypothetical minimum-volume request from live symbol specs to prove
the execution path (request shape, filling mode, SL/TP distance acceptance,
margin calculation) works against the demo broker. This is NOT a strategy
trade and creates no position.
"""
import os
import sys

import MetaTrader5 as mt5

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from service import filling_type  # noqa: E402  (importing service must not start it; guarded by __main__)


def main():
    if not mt5.initialize():
        print("INIT FAILED", mt5.last_error())
        return 1
    ai = mt5.account_info()
    si = mt5.symbol_info("XAUUSD")
    tick = mt5.symbol_info_tick("XAUUSD")
    print(f"demo={ai.trade_mode == 0} currency={ai.currency} balance={ai.balance}")
    print(f"bid={si.bid} ask={si.ask} spread_pts={si.spread} stops_level={si.trade_stops_level} "
          f"filling_mode={si.filling_mode} vol_min={si.volume_min}")
    vol = float(si.volume_min)
    sl = round(si.ask - 5.0, 2)
    tp = round(si.ask + 5.0, 2)
    req = {"action": mt5.TRADE_ACTION_DEAL, "symbol": "XAUUSD", "volume": vol,
           "type": mt5.ORDER_TYPE_BUY, "price": float(si.ask), "sl": sl, "tp": tp,
           "magic": 261214, "comment": "BONZO-PIPELINE-CHECK", "type_time": mt5.ORDER_TIME_GTC,
           "type_filling": filling_type(si)}
    chk = mt5.order_check(req)
    print("order_check:", chk)
    if chk:
        print(f"retcode={chk.retcode} comment={chk.comment!r} margin={chk.margin}")
    print("positions_after_check:", len(mt5.positions_get(symbol="XAUUSD") or []))
    mt5.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
