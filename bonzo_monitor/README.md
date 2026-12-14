# BONZO L2 Observation Monitor (Phase D)

Read-only market/zone/confirmation-candidate/position monitoring service.
It contains **no order submission, modification, closing, or pending-order
calls** (verify: search `monitor.py` for `order_send`, `TRADE_ACTION`,
`position_close` — zero matches). The MT5 terminal's Algo Trading switch is
never touched by this service.

## Run (Python 3.13 — the interpreter that has the official MetaTrader5 package)

```powershell
Start-Process py -ArgumentList '-3.13','C:\ORC\bonzo_monitor\monitor.py' `
  -WorkingDirectory 'C:\ORC\bonzo_monitor' -PassThru
```

## Stop

```powershell
$p = Get-Content C:\ORC\bonzo_monitor\monitor.pid
Stop-Process -Id $p
```

(SIGINT/SIGTERM are handled: the service logs `SERVICE_STOPPED`, removes the
pid file, and shuts down MT5 cleanly.)

## Outputs

| File | Contents |
| --- | --- |
| `state/state.json` | Heartbeat (rewritten ~2×/s): connection, tick, spreads, H1 structure, full TJL2 register, zones currently inside, awaiting-confirmation map, unresolved register |
| `logs/events.jsonl` | Append-only event log — the agent notification mechanism (file-based; the agent polls this + `state.json`) |
| `monitor.pid` | PID of the running python process (singleton guard) |

Events: `SERVICE_STARTED`, `ZONE_REGISTER_BUILT`, `ZONE_PROXIMITY`,
`ZONE_ENTRY_DETECTED`, `ZONE_EXIT_DETECTED`, `ZONE_EXTENSION_DETECTED`,
`M5_ENGULFING_CANDIDATE`, `M1_STRUCTURAL_BREAK_UNCLASSIFIED`,
`POSITION_SNAPSHOT`, `POSITION_CHANGED`, `STALE_TICK`, `TICK_FEED_RECOVERED`,
`MT5_DISCONNECTED`, `MT5_RECONNECTED`, `MONITOR_ERROR`, `SERVICE_STOPPED`.

## Strategy integrity (what the service deliberately does NOT do)

- Never certifies MSS/CHoCH — M1 breaks are logged **unclassified** (U1/U2).
- Never declares zone invalidation — trigger unresolved (U8).
- Certifies no QML zones (U5) and computes no AOI (U7).
- Produces no SL/TP values (U3/U4) and **cannot trade** (Phase D restriction).
- D03 extension is detected **live only** (completed H1 candle during a zone
  interaction). Historical sweeps are not retroactively applied — D03 sweep
  locality is unspecified, and an all-history scan was verified to falsely
  extend 177/208 zones. Flagged for owner clarification.
- M5 engulfing candidates are evaluated on completed candles only, reporting
  overlap vs both original and effective (extended) spans. For extended
  zones the M5-only restriction is recorded on every event.
