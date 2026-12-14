# BONZO L2 Live System (Phases E–H)

Python-first trading system implementing the adopted decisions in
`docs/OWNER_STRATEGY_DECISIONS.md`. Demo account only — execution is
double-gated and fails closed.

## Start / inspect / stop

```powershell
# Start (detached; survives the agent session)
Start-Process py -ArgumentList '-3.13','C:\ORC\bonzo_system\service.py' `
  -WorkingDirectory 'C:\ORC\bonzo_system' `
  -RedirectStandardOutput 'C:\ORC\bonzo_system\logs\stdout.log' `
  -RedirectStandardError 'C:\ORC\bonzo_system\logs\stderr.log'

# Inspect
Get-Content C:\ORC\bonzo_system\service.pid
Get-Content C:\ORC\bonzo_system\state\state.json -TotalCount 60
Get-Content C:\ORC\bonzo_system\logs\journal.jsonl -Tail 20

# Stop gracefully (SIGTERM handler) or force
Stop-Process -Id (Get-Content C:\ORC\bonzo_system\service.pid)

# Tests / pipeline rehearsal (order_check only, never sends)
py -3.13 C:\ORC\bonzo_system\tests\test_strategy.py
py -3.13 C:\ORC\bonzo_system\tools\pipeline_check.py

# Historical validation replay
py -3.13 C:\ORC\bonzo_system\backtest.py
```

## Execution gate (Phase F §5.4) — OWNER APPROVAL REQUIRED

No owner-approved risk configuration existed in the workspace. `config.json`
ships a **proposed** conservative demo configuration with
`execution_enabled=false` and `owner_approved=false`. The service refuses to
send orders unless BOTH flags are true AND the account re-verifies as DEMO
(`trade_mode==0`) at validation time. Proposed values awaiting owner approval:

| Setting | Proposed |
| --- | --- |
| Risk per trade | 1.0% of balance |
| Max volume | 0.10 lots |
| Max simultaneous positions | 1 |
| Max spread | 30 points |
| Max daily loss | 3.0% of balance |
| Max total exposure | 2.0% of balance |

To enable after approval: set both flags true in `config.json`, restart.

## Residual gaps R1–R5 handling

- **R1 QML diagrams** — not in workspace; QML candidates are logged
  non-executable; TJL2 unaffected.
- **R2 AOI ATR lookback** — proposed 14-period M5 ATR in config
  (`PROPOSED_R2…AWAITING_OWNER_APPROVAL`); AOI contextual only, never gates trades.
- **R3 Pivot ties** — adopted convention: differences within one tick are
  equal; pivots must exceed neighbours by >1 tick (tested).
- **R4 QML M5 overlap** — not applied to QML; QML confirmation path is M1
  MSS/CHoCH only (and non-executable under R1 regardless).
- **R5 Sweep-SL scope (interpretation)** — sweep SL applies to swept-and-returned
  setups; unswept setups retain zone-boundary SL. Recorded for owner ratification.

## Validation summary (2026-12-14)

Full stored-depth replay (broker caps at 100k bars/TF; M1 from 2026-09-03,
M5 from 2025-07-18, H1 ~2y structural counts), live-equivalent (one execution
per zone, MSS deduped per pivot, invalidation on all live zones). Identical
data/assumptions. Both modes share the new sweep lifecycle for zone validity;
they differ in (a) SL basis and (b) the confirmation-after-return timing gate
(applied only in sweep mode), so the gap reflects timing+SL combined:
- **Boundary-SL mode:** 225 trades, win 38.22%, PF 1.158, expectancy +$6.51,
  net +$1,464.56, max DD $1,270.51, avg SL distance 8.61, SL freq 64.4%.
- **Sweep SL (U9, current):** 188 trades, win 39.89%, PF 1.222, expectancy
  +$9.64, net +$1,812.93, max DD $1,181.22, avg SL distance 9.09, SL freq
  62.8%; 1,127 returned sweeps / 1,380 excessive (zone-lifecycle level),
  20 trades on sweep-extreme basis (+$1,006.56 of net).
Simulation assumptions are in `config.json` (spread/slippage/commission
proxies). **Short-window (~102-day M1) implementation-correctness evidence
only — not profitability, and not a 2-year execution result (M1/M5 depth
unavailable).** Pre-sweep lifecycle baseline preserved in
`validation/results_2y.json`; compare `results_boundary.json` vs
`results_sweep.json`. AOI enablement gate (U10): untightened AOI PF 0.849 and
V1 (min4/.75/M1-only) PF 0.875 rejected; **V2 (min4/.75/dual M1+M5) passed**
— AOI subset 40 trades, PF 1.203, expectancy +$8.36, combined PF 1.265 —
and was briefly live; V3 (min6/purity1.0) failed (9 trades, PF 0.96).
**Location-direction correction:** direction is now by location vs price
(overhead=SELL, underneath=BUY). Location-V2: AOI PF 2.636 but only 19 trades
(gate ≥20 failed, profit concentrated in 2 trades). Widened spans
(pad 0.25/0.5/1.0×ATR) all failed (AOI PF 0.954/0.783/0.337) — funnel shows
79.6% of AOI episodes exit with no confirmation leg. **Owner override (14 Dec 2026):** AOI execution **enabled with raw clusters**
(location-V2, pad 0) despite the 19-trade gate miss; TJL2 trading unchanged.
Variant files: `validation/results_aoi_v1.json` / `v2` / `v3` / `v2loc` /
`pad025` / `pad05` / `pad10`.

## Files

| File | Role |
| --- | --- |
| `strategy.py` | Pure strategy core (U1–U8, R3 ties, AOI DBSCAN) |
| `service.py` | Live loop: zones, confirmation, eligibility, gated execution, 15s position monitor, journal |
| `backtest.py` | Chronological validation replay |
| `tools/pipeline_check.py` | `order_check` rehearsal (never sends) |
| `tests/test_strategy.py` + `tests/test_sweep.py` + `tests/test_aoi.py` | 57 unit tests (25 + 24 + 8) |
| `state/state.json` | Heartbeat + register + positions |
| `logs/journal.jsonl` | Append-only trade/event journal |
