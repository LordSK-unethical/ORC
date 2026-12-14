"""BONZO L2 pure strategy core (no MT5, no I/O).

Implements the owner-adopted decisions in docs/OWNER_STRATEGY_DECISIONS.md:
D02/D03/D04, U1 MSS, U2 CHoCH, U3 structural SL buffer, U4 predecessor TJL1,
U5 QML handling (non-executable, R1), U6 merging, U7 AOI (contextual),
U8 invalidation/extension/overlap/arbitration/mixed context.

R3 tie convention (owner-directed, Phase E-H section 8): highs/lows whose
difference is within one valid symbol tick are treated as EQUAL. A pivot
requires exceeding every neighbour by MORE than one tick. Ties therefore
produce no pivot; no component candle is ever silently substituted.

All candles are dicts: {"time": int epoch(open), "o","h","l","c": float}.
Only completed candles are ever fed in.
"""

import math

EPS = 1e-9


def _eq(a, b, tick):
    return abs(a - b) <= tick + EPS


def find_pivots(candles, left, right, tick):
    """Pivot indices. Strictly exceeds neighbours by >1 tick (R3 ties excluded)."""
    highs, lows = [], []
    n = len(candles)
    for i in range(left, n - right):
        h = candles[i]["h"]; l = candles[i]["l"]
        if all(h > candles[i - k]["h"] + tick + EPS for k in range(1, left + 1)) and \
           all(h > candles[i + k]["h"] + tick + EPS for k in range(1, right + 1)):
            highs.append(i)
        if all(l < candles[i - k]["l"] - tick - EPS for k in range(1, left + 1)) and \
           all(l < candles[i + k]["l"] - tick - EPS for k in range(1, right + 1)):
            lows.append(i)
    return highs, lows


def tag_swings(candles, indices, kind, tick=0.01):
    out, prev = [], None
    for idx in indices:
        price = candles[idx]["h"] if kind == "H" else candles[idx]["l"]
        if prev is None:
            tag = "first"
        elif kind == "H":
            tag = "HH" if price > prev + tick + EPS else ("LH" if price < prev - tick - EPS else "EQ")
        else:
            tag = "HL" if price > prev + tick + EPS else ("LL" if price < prev - tick - EPS else "EQ")
        out.append({"index": idx, "time": candles[idx]["time"], "price": price, "tag": tag})
        prev = price
    return out


class StructureTracker:
    """Incremental H1/M1 structure tracker.

    Feed completed candles in order. Confirmed pivots (right-side candles
    received) update swing tags, trend and protected swings. Each fed candle
    is then tested for U1 MSS / U2 CHoCH against the state as of that close.
    Trend starts MIXED; it is established by HH+HL (bullish) or LH+LL
    (bearish) sequences, retained while its protected swing is intact, and
    returns to MIXED after a CHoCH break until a new sequence establishes.
    """

    def __init__(self, left, right, tick, timeframe):
        self.L, self.R, self.tick = left, right, tick
        self.tf = timeframe
        self.candles = []
        self.swing_highs = []   # confirmed, tagged
        self.swing_lows = []
        self.trend = "MIXED"
        self.protected_bull = None  # latest HL swing low dict
        self.protected_bear = None  # latest LH swing high dict
        self._mss_emitted = set()       # (direction, pivot_time) dedupe
        self._unclass_emitted = set()   # (direction, pivot_time) dedupe

    def _confirm_pivots(self):
        """Confirm pivot at index len-1-R if it qualifies (called per candle)."""
        i = len(self.candles) - 1 - self.R
        if i < self.L:
            return []
        events = []
        h = self.candles[i]["h"]; l = self.candles[i]["l"]
        if all(h > self.candles[i - k]["h"] + self.tick + EPS for k in range(1, self.L + 1)) and \
           all(h > self.candles[i + k]["h"] + self.tick + EPS for k in range(1, self.R + 1)):
            prev = self.swing_highs[-1]["price"] if self.swing_highs else None
            tag = "first" if prev is None else ("HH" if h > prev + self.tick + EPS else ("LH" if h < prev - self.tick - EPS else "EQ"))
            sw = {"index": i, "time": self.candles[i]["time"], "price": h, "tag": tag}
            self.swing_highs.append(sw)
            if tag == "LH":
                self.protected_bear = sw
            events.append(("HIGH", sw))
        if all(l < self.candles[i - k]["l"] - self.tick - EPS for k in range(1, self.L + 1)) and \
           all(l < self.candles[i + k]["l"] - self.tick - EPS for k in range(1, self.R + 1)):
            prev = self.swing_lows[-1]["price"] if self.swing_lows else None
            tag = "first" if prev is None else ("HL" if l > prev + self.tick + EPS else ("LL" if l < prev - self.tick - EPS else "EQ"))
            sw = {"index": i, "time": self.candles[i]["time"], "price": l, "tag": tag}
            self.swing_lows.append(sw)
            if tag == "HL":
                self.protected_bull = sw
            events.append(("LOW", sw))
        return events

    def _update_trend_from_swings(self):
        h, l = self.swing_highs, self.swing_lows
        if len(h) >= 2 and len(l) >= 2 and h[-1]["tag"] == "HH" and l[-1]["tag"] == "HL":
            # only establish if the HH/HL pair is the most recent sequence
            if h[-1]["time"] > l[-2]["time"] and l[-1]["time"] > h[-2]["time"]:
                self.trend = "BULLISH"
        elif len(h) >= 2 and len(l) >= 2 and h[-1]["tag"] == "LH" and l[-1]["tag"] == "LL":
            if h[-1]["time"] > l[-2]["time"] and l[-1]["time"] > h[-2]["time"]:
                self.trend = "BEARISH"

    def feed(self, candle):
        """Feed one completed candle; return MSS/CHoCH events at its close."""
        self.candles.append(candle)
        self._confirm_pivots()
        self._update_trend_from_swings()
        events = []
        o, h, l, c = candle["o"], candle["h"], candle["l"], candle["c"]
        rng = h - l
        body = abs(c - o)
        body_pct = (100.0 * body / rng) if rng > 0 else 0.0
        t = candle["time"]
        # --- Bullish breaks (MSS deduped per broken pivot; U2 unclassified recorded) ---
        latest_high = self.swing_highs[-1] if self.swing_highs else None
        bull_qualified = False
        if latest_high and c > latest_high["price"] and c > o and body_pct >= 50.0:
            key = ("BUY", latest_high["time"])
            if key not in self._mss_emitted:
                self._mss_emitted.add(key)
                bull_qualified = True
                events.append({"type": "MSS", "direction": "BUY", "timeframe": self.tf,
                               "candle_time": t, "close": c, "body_pct": round(body_pct, 1),
                               "broken_pivot": {"kind": "SWING_HIGH", "time": latest_high["time"],
                                                "price": latest_high["price"], "tag": latest_high["tag"]}})
        if self.trend == "BEARISH" and self.protected_bear and c > self.protected_bear["price"]:
            bull_qualified = True
            events.append({"type": "CHoCH", "direction": "BUY", "timeframe": self.tf,
                           "candle_time": t, "close": c, "body_pct": round(body_pct, 1),
                           "broken_pivot": {"kind": "PROTECTED_LH", "time": self.protected_bear["time"],
                                            "price": self.protected_bear["price"], "tag": self.protected_bear["tag"]}})
        if latest_high and c > latest_high["price"] and c > latest_high["price"] and not bull_qualified:
            key = ("BUY", latest_high["time"])
            if key not in self._mss_emitted and key not in self._unclass_emitted:
                self._unclass_emitted.add(key)
                events.append({"type": "UNCLASSIFIED_BREAK", "direction": "BUY", "timeframe": self.tf,
                               "candle_time": t, "close": c, "body_pct": round(body_pct, 1),
                               "broken_pivot": {"kind": "SWING_HIGH", "time": latest_high["time"],
                                                "price": latest_high["price"], "tag": latest_high["tag"]},
                               "reason": "close beyond pivot but MSS/CHoCH criteria not met (U1/U2)"})
        # --- Bearish breaks ---
        latest_low = self.swing_lows[-1] if self.swing_lows else None
        bear_qualified = False
        if latest_low and c < latest_low["price"] and c < o and body_pct >= 50.0:
            key = ("SELL", latest_low["time"])
            if key not in self._mss_emitted:
                self._mss_emitted.add(key)
                bear_qualified = True
                events.append({"type": "MSS", "direction": "SELL", "timeframe": self.tf,
                               "candle_time": t, "close": c, "body_pct": round(body_pct, 1),
                               "broken_pivot": {"kind": "SWING_LOW", "time": latest_low["time"],
                                                "price": latest_low["price"], "tag": latest_low["tag"]}})
        if self.trend == "BULLISH" and self.protected_bull and c < self.protected_bull["price"]:
            bear_qualified = True
            events.append({"type": "CHoCH", "direction": "SELL", "timeframe": self.tf,
                           "candle_time": t, "close": c, "body_pct": round(body_pct, 1),
                           "broken_pivot": {"kind": "PROTECTED_HL", "time": self.protected_bull["time"],
                                            "price": self.protected_bull["price"], "tag": self.protected_bull["tag"]}})
        if latest_low and c < latest_low["price"] and not bear_qualified:
            key = ("SELL", latest_low["time"])
            if key not in self._mss_emitted and key not in self._unclass_emitted:
                self._unclass_emitted.add(key)
                events.append({"type": "UNCLASSIFIED_BREAK", "direction": "SELL", "timeframe": self.tf,
                               "candle_time": t, "close": c, "body_pct": round(body_pct, 1),
                               "broken_pivot": {"kind": "SWING_LOW", "time": latest_low["time"],
                                                "price": latest_low["price"], "tag": latest_low["tag"]},
                               "reason": "close beyond pivot but MSS/CHoCH criteria not met (U1/U2)"})
        # --- trend transitions after breaks (U8-G) ---
        for ev in events:
            if ev["type"] == "CHoCH":
                self.trend = "MIXED"
                self.protected_bull = self.protected_bull if ev["direction"] == "BUY" else None
                self.protected_bear = self.protected_bear if ev["direction"] == "SELL" else None
                if ev["direction"] == "BUY":
                    self.protected_bear = None
                else:
                    self.protected_bull = None
            elif ev["type"] == "MSS":
                want = "BULLISH" if ev["direction"] == "BUY" else "BEARISH"
                if self.trend == "MIXED":
                    self.trend = want
        return events


def atr_wilder(candles, period=14):
    """Wilder ATR over the supplied completed candles (None if insufficient)."""
    if len(candles) < period + 1:
        return None
    trs = []
    for i in range(1, len(candles)):
        h, l, pc = candles[i]["h"], candles[i]["l"], candles[i - 1]["c"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    atr = sum(trs[:period]) / period
    for tr in trs[period:]:
        atr = (atr * (period - 1) + tr) / period
    return atr


def sl_buffer(spread_price, atr14_h1):
    """U3: B = max(2*spread, 0.10*ATR(14,H1))."""
    parts = [2.0 * spread_price]
    if atr14_h1 is not None:
        parts.append(0.10 * atr14_h1)
    return max(parts)


def round_outward(price, tick, direction):
    """Round SL outward (away from entry): SELL-side SL up, BUY-side SL down."""
    units = price / tick
    if direction == "SELL_SL":   # stop above entry: round up
        return math.ceil(units - 1e-9) * tick
    return math.floor(units + 1e-9) * tick  # stop below entry: round down


def build_tjl2_candidates(h1, tick):
    """TJL2 candidates from completed H1 candles (1L/1R, R3 ties).

    Returns zones with geometry, D02 activation/availability, and the U4
    predecessor TJL1 (preceding opposing swing). Dynamic lifecycle state
    (extension/invalidation) is applied separately via apply_h1_close.
    """
    hi_idx, lo_idx = find_pivots(h1, 1, 1, tick)
    hlabs = tag_swings(h1, hi_idx, "H", tick)
    llabs = tag_swings(h1, lo_idx, "L", tick)
    zones = []

    def prev_before(tags, index):
        prevs = [t for t in tags if t["index"] < index]
        return prevs[-1] if prevs else None

    for s in llabs:
        if s["tag"] != "HL":
            continue
        i = s["index"]; c = h1[i]
        body_bot = min(c["o"], c["c"]); wick_low = c["l"]
        prev_high = prev_before(hlabs, i)
        act = next((t for t in hlabs if t["index"] > i and
                    (prev_high is None or t["price"] > prev_high["price"] + tick + EPS)), None)
        zones.append({
            "zone_id": f"TJL2-BULLISH@{s['time']}", "family": "TJL2", "direction": "BUY",
            "origin_tag": "HL", "origin_time": s["time"], "origin_index": i,
            "zone_low": wick_low, "zone_high": body_bot, "width": body_bot - wick_low,
            "eff_low": wick_low, "eff_high": body_bot,
            "activated": act is not None,
            "activation_time": act["time"] if act else None,
            "available_from": act["time"] + 3600 if act else None,
            "predecessor_tjl1": prev_high["price"] if prev_high else None,
            "predecessor_kind": "SWING_HIGH" if prev_high else None,
            "extended": False, "sweep_time": None, "invalidated": False, "invalidation_time": None,
            "sweep_state": "NONE", "sweep_extreme": None, "sweep_start_time": None, "sweep_return_time": None,
        })
    for s in hlabs:
        if s["tag"] != "LH":
            continue
        i = s["index"]; c = h1[i]
        body_top = max(c["o"], c["c"]); wick_high = c["h"]
        prev_low = prev_before(llabs, i)
        act = next((t for t in llabs if t["index"] > i and
                    (prev_low is None or t["price"] < prev_low["price"] - tick - EPS)), None)
        zones.append({
            "zone_id": f"TJL2-BEARISH@{s['time']}", "family": "TJL2", "direction": "SELL",
            "origin_tag": "LH", "origin_time": s["time"], "origin_index": i,
            "zone_low": body_top, "zone_high": wick_high, "width": wick_high - body_top,
            "eff_low": body_top, "eff_high": wick_high,
            "activated": act is not None,
            "activation_time": act["time"] if act else None,
            "available_from": act["time"] + 3600 if act else None,
            "predecessor_tjl1": prev_low["price"] if prev_low else None,
            "predecessor_kind": "SWING_LOW" if prev_low else None,
            "extended": False, "sweep_time": None, "invalidated": False, "invalidation_time": None,
            "sweep_state": "NONE", "sweep_extreme": None, "sweep_start_time": None, "sweep_return_time": None,
        })
    zones.sort(key=lambda z: z["origin_time"])
    return zones, hlabs, llabs


def apply_h1_close(zone, candle, interacted):
    """Advance one zone by one completed H1 candle (U8-A/B + sweep lifecycle).

    Returns "INVALIDATED" | "EXTENDED" | "SWEEPING" | "EXCESSIVE" | None.
    ("EXTENDED" = sweep sequence returned: D03 extension certified.)

    Deterministic sweep lifecycle (owner update, 14 Dec 2026):
    - SWEEPING starts when a completed H1 candle's wick strictly crosses the
      ORIGINAL outer boundary (boundary touch is not a sweep) during zone
      interaction/overlap, after availability. Wick alone establishes the
      extreme; the extreme is the min-low/max-high across the whole sequence.
    - While SWEEPING, the invalidation boundary is the permitted 2.5x
      boundary (original -/+ 1.5W): closes below the original but above the
      permitted boundary continue the sequence instead of invalidating.
    - RETURNED when a candle closes back on the defended side (close beyond
      the original outer boundary, back inside): extension certified once,
      effective boundary expands 1.5W, extreme freezes immutably.
    - EXCESSIVE when any wick exceeds the permitted 2.5x boundary: setup is
      invalid forever (never clamped, never executable via later confirmation).
    - Outside a sweep, U8-A applies unchanged: completed H1 close beyond the
      effective boundary invalidates permanently.
    """
    if zone["invalidated"] or not zone["activated"]:
        return None
    if zone["available_from"] is None or candle["time"] < zone["available_from"]:
        return None
    buy = zone["direction"] == "BUY"
    close = candle["c"]
    width = zone["width"]
    hyp_outer = (zone["zone_low"] - 1.5 * width) if buy else (zone["zone_high"] + 1.5 * width)
    eff_outer = zone["eff_low"] if buy else zone["eff_high"]
    state = zone.get("sweep_state", "NONE")
    cross_wick = (candle["l"] < zone["zone_low"]) if buy else (candle["h"] > zone["zone_high"])
    beyond_hyp = (candle["l"] < hyp_outer) if buy else (candle["h"] > hyp_outer)
    inv_boundary = hyp_outer if state == "SWEEPING" else eff_outer
    closed_beyond = (close < inv_boundary) if buy else (close > inv_boundary)

    def invalidate():
        zone["invalidated"] = True
        zone["invalidation_time"] = candle["time"]
        return "INVALIDATED"

    if state in ("RETURNED", "EXCESSIVE"):
        return invalidate() if closed_beyond else None

    if cross_wick and beyond_hyp:
        # Excessive sweep: record extreme, setup permanently invalid (not clamped).
        extreme = candle["l"] if buy else candle["h"]
        prev = zone.get("sweep_extreme")
        zone["sweep_extreme"] = extreme if prev is None else (min(prev, extreme) if buy else max(prev, extreme))
        if zone.get("sweep_start_time") is None:
            zone["sweep_start_time"] = candle["time"]
        zone["sweep_state"] = "EXCESSIVE"
        if closed_beyond:
            zone["invalidated"] = True
            zone["invalidation_time"] = candle["time"]
        return "EXCESSIVE"

    overlaps_orig = candle["h"] > zone["zone_low"] and candle["l"] < zone["zone_high"]
    # A within-permitted-boundary crossing candle starts/continues the sweep
    # sequence instead of immediately invalidating (multi-candle sequence).
    sweep_exempt = cross_wick and (interacted or overlaps_orig)
    if closed_beyond and state != "SWEEPING" and not sweep_exempt:
        return invalidate()

    if not (interacted or overlaps_orig):
        return None

    if state == "NONE":
        if not cross_wick:
            return None
        zone["sweep_state"] = "SWEEPING"
        zone["sweep_start_time"] = candle["time"]
        zone["sweep_extreme"] = candle["l"] if buy else candle["h"]
        state = "SWEEPING"
    if state == "SWEEPING":
        extreme = candle["l"] if buy else candle["h"]
        zone["sweep_extreme"] = min(zone["sweep_extreme"], extreme) if buy else max(zone["sweep_extreme"], extreme)
        returned = (close > zone["zone_low"]) if buy else (close < zone["zone_high"])
        if not returned:
            return "SWEEPING"
        zone["sweep_state"] = "RETURNED"
        zone["sweep_return_time"] = candle["time"]
        zone["sweep_time"] = candle["time"]
        zone["extended"] = True
        if buy:
            zone["eff_low"] = zone["zone_low"] - 1.5 * width
        else:
            zone["eff_high"] = zone["zone_high"] + 1.5 * width
        return "EXTENDED"
    return None


def sweep_sl_price(direction, sweep_extreme, buffer, tick):
    """Sweep-based SL (owner update): beyond actual sweep extreme +/- buffer."""
    if direction == "BUY":
        return round_outward(sweep_extreme - buffer, tick, "BUY_SL")
    return round_outward(sweep_extreme + buffer, tick, "SELL_SL")


def confirmation_timing_ok(zone, conf_close_time):
    """Chronology rule (owner update sec.4): confirmation must not precede the
    sweep return. RETURNED setups require conf close >= return H1 close;
    SWEEPING/EXCESSIVE setups never qualify on timing. Unswept zones: True."""
    state = zone.get("sweep_state", "NONE")
    if state == "EXCESSIVE":
        return False
    if state == "SWEEPING":
        return False
    if state == "RETURNED":
        return conf_close_time >= zone["sweep_return_time"] + 3600
    return True


def sweep_sl_for_zone(zone, buffer, tick):
    """SL selection. Returns (price|None, basis, reason).

    RETURNED + known extreme -> sweep-based SL (mandatory for swept setups).
    EXCESSIVE/SWEEPING -> None (non-executable; never fall back silently here).
    NONE -> ordinary U3 effective-boundary SL (preserved non-sweep path).
    """
    state = zone.get("sweep_state", "NONE")
    if state == "EXCESSIVE":
        return None, "EXCESSIVE_SWEEP", "EXCESSIVE_SWEEP_INVALID_SETUP"
    if state == "SWEEPING":
        return None, "SWEEP_NOT_RETURNED", "SWEEP_NOT_RETURNED"
    if state == "RETURNED":
        extreme = zone.get("sweep_extreme")
        if extreme is None:
            return None, "SWEEP_EXTREME_MISSING", "MISSING_SWEEP_EXTREME"
        return sweep_sl_price(zone["direction"], extreme, buffer, tick), "SWEEP_EXTREME", "OK"
    boundary = zone["eff_low"] if zone["direction"] == "BUY" else zone["eff_high"]
    return round_outward(boundary - buffer if zone["direction"] == "BUY" else boundary + buffer,
                         tick, "BUY_SL" if zone["direction"] == "BUY" else "SELL_SL"), "ZONE_BOUNDARY", "OK"


def broker_distance_ok(entry, sl, tp, stops_level_price):
    """Broker minimum stop distance: never move SL closer; fail if incompatible."""
    if sl is None or tp is None or entry is None:
        return False
    return abs(entry - sl) >= stops_level_price and abs(tp - entry) >= stops_level_price


def replay_invalidation(zones, h1):
    """Initialise historical invalidation from completed H1 closes (U8-A).

    At live startup, zones whose structure was already closed through after
    availability must start invalidated (extensions are NOT retro-applied,
    per U8-B, so historical replay uses original boundaries). Live extension
    state observed by a running service is carried over separately.
    Returns count newly invalidated.
    """
    count = 0
    for z in zones:
        if not z["activated"] or z["invalidated"] or z["available_from"] is None:
            continue
        for c in h1:
            if c["time"] < z["available_from"]:
                continue
            if z["direction"] == "BUY" and c["c"] < z["zone_low"]:
                z["invalidated"] = True; z["invalidation_time"] = c["time"]; count += 1; break
            if z["direction"] == "SELL" and c["c"] > z["zone_high"]:
                z["invalidated"] = True; z["invalidation_time"] = c["time"]; count += 1; break
    return count


def merge_zones(zones):
    """U6 conservative merging over activated, non-invalidated zones.

    Groups same-family same-direction positively-overlapping compatible zones.
    Merged record preserves component IDs/geometries/associations; available
    at latest component activation; executable only if associations reconcile
    (all same predecessor price or a single association present).
    """
    pool = [z for z in zones if z["activated"] and not z["invalidated"]]
    parent = list(range(len(pool)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for a in range(len(pool)):
        for b in range(a + 1, len(pool)):
            za, zb = pool[a], pool[b]
            if za["family"] != zb["family"] or za["direction"] != zb["direction"]:
                continue
            overlap = min(za["eff_high"], zb["eff_high"]) - max(za["eff_low"], zb["eff_low"])
            if overlap > EPS:
                union(a, b)
    groups = {}
    for i, z in enumerate(pool):
        groups.setdefault(find(i), []).append(z)
    merged = []
    for comps in groups.values():
        if len(comps) < 2:
            continue
        preds = {c["predecessor_tjl1"] for c in comps if c["predecessor_tjl1"] is not None}
        merged.append({
            "zone_id": "MERGED-" + "+".join(c["zone_id"] for c in comps),
            "family": comps[0]["family"], "direction": comps[0]["direction"],
            "component_ids": [c["zone_id"] for c in comps],
            "eff_low": min(c["eff_low"] for c in comps),
            "eff_high": max(c["eff_high"] for c in comps),
            "available_from": max(c["available_from"] for c in comps),
            "predecessor_tjl1s": sorted(preds),
            "executable": len(preds) <= 1,
            "note": "U6 merged record; execution remains per-component (conservative)",
        })
    return merged


def qml_anchor_candidates(h1, tick):
    """Informational QML anchors only (R1).

    Diagram geometry was not available in the workspace, so no QML zone
    geometry is constructed and every candidate is NON-EXECUTABLE.
    """
    hi_idx, lo_idx = find_pivots(h1, 1, 1, tick)
    cands = []
    for i in lo_idx:
        cands.append({"family": "QML", "direction": "BUY", "anchor_kind": "EARLIER_SWING_LOW",
                      "anchor_time": h1[i]["time"], "anchor_price": h1[i]["l"],
                      "geometry": None, "executable": False,
                      "reason": "R1_DIAGRAM_GEOMETRY_UNAVAILABLE"})
    for i in hi_idx:
        cands.append({"family": "QML", "direction": "SELL", "anchor_kind": "EARLIER_SWING_HIGH",
                      "anchor_time": h1[i]["time"], "anchor_price": h1[i]["h"],
                      "geometry": None, "executable": False,
                      "reason": "R1_DIAGRAM_GEOMETRY_UNAVAILABLE"})
    return sorted(cands, key=lambda c: c["anchor_time"])


def engulfing_direction(prev, cur):
    """'BUY' bullish engulfing, 'SELL' bearish engulfing, else None."""
    p_lo, p_hi = min(prev["o"], prev["c"]), max(prev["o"], prev["c"])
    c_lo, c_hi = min(cur["o"], cur["c"]), max(cur["o"], cur["c"])
    if c_lo <= p_lo + EPS and c_hi >= p_hi - EPS:
        if cur["c"] > cur["o"]:
            return "BUY"
        if cur["c"] < cur["o"]:
            return "SELL"
    return None


def engulfing_overlaps(cur, zone):
    """Both overlap metrics (see skill §11.2 vs orchestrator §4.4 wording)."""
    c_lo, c_hi = min(cur["o"], cur["c"]), max(cur["o"], cur["c"])
    body_h = max(c_hi - c_lo, EPS)

    def pct(lo, hi):
        w = hi - lo
        ov = max(0.0, min(c_hi, hi) - max(c_lo, lo))
        return {"overlap": ov,
                "pct_of_zone": (100.0 * ov / w if w > 0 else 0.0),
                "pct_of_body": 100.0 * ov / body_h}

    return {"original": pct(zone["zone_low"], zone["zone_high"]),
            "effective": pct(zone["eff_low"], zone["eff_high"]),
            "body_low": c_lo, "body_high": c_hi}


def m5_engulfing_qualifies(cur, zone):
    """Skill §11.2 rule: overlap >= 50% of the (original) TJL2 zone span."""
    ov = engulfing_overlaps(cur, zone)
    return ov["original"]["pct_of_zone"] >= 50.0, ov


def dbscan_aoi(points, atr_value, epsilon=0.50, min_samples=2):
    """U7 DBSCAN over structural point prices.

    Distance = sqrt(|p1-p2| / ATR) (metric as adopted; ATR lookback R2-open).
    Points retained; noise returned explicitly. Returns (clusters, noise_ids).
    """
    n = len(points)
    if n == 0 or not atr_value or atr_value <= 0:
        return [], list(range(n))

    def dist(a, b):
        return math.sqrt(abs(points[a]["price"] - points[b]["price"]) / atr_value)

    neighbors = [[j for j in range(n) if dist(i, j) <= epsilon] for i in range(n)]
    labels = [None] * n
    cid = 0
    for i in range(n):
        if labels[i] is not None:
            continue
        if len(neighbors[i]) < min_samples:
            labels[i] = "noise"
            continue
        labels[i] = cid
        stack = list(neighbors[i])
        while stack:
            j = stack.pop()
            if labels[j] == "noise":
                labels[j] = cid
            if labels[j] is not None:
                continue
            labels[j] = cid
            if len(neighbors[j]) >= min_samples:
                stack.extend(neighbors[j])
        cid += 1
    clusters = []
    for c in range(cid):
        members = [points[i] for i in range(n) if labels[i] == c]
        if members:
            clusters.append({
                "cluster_id": c,
                "low": min(m["price"] for m in members),
                "high": max(m["price"] for m in members),
                "count": len(members),
                "times": [m["time"] for m in members],
            })
    noise = [points[i] for i in range(n) if labels[i] == "noise"]
    return clusters, noise


def build_aoi_zones(m5, h1, tick, available_from, atr_value, min_points=2, purity=0.5, ref_price=None,
                    pad_atr_mult=0.0):
    """AOI tradable zones (owner amendment U10, corrected 14 Dec 2026).

    Direction by LOCATION relative to ref_price (owner correction): a cluster
    ABOVE price is resistance -> SELL proposal; a cluster BELOW price is
    support -> BUY proposal; price inside the cluster at build -> skipped
    (direction undefined this snapshot). Point-kind purity is retained only as
    a quality filter (majority share), never as direction. Zone span = cluster
    point-price range. TP = U4 predecessor (last H1 opposing swing before the
    cluster's latest point). AOI zones never merge with TJL2/QML and do not
    participate in the TJL2 sweep lifecycle (sweep_state stays NONE ->
    boundary SL path). Returns (zones, clusters, noise).
    """
    mh, ml = find_pivots(m5, 2, 2, tick)
    pts = [{"price": m5[i]["h"], "time": m5[i]["time"], "kind": "H"} for i in mh] + \
          [{"price": m5[i]["l"], "time": m5[i]["time"], "kind": "L"} for i in ml]
    clusters, noise = dbscan_aoi(pts, atr_value, 0.50, 2)
    hi_idx, lo_idx = find_pivots(h1, 1, 1, tick)
    hlabs = tag_swings(h1, hi_idx, "H", tick)
    llabs = tag_swings(h1, lo_idx, "L", tick)
    zones = []
    for cl in clusters:
        # member kinds from points in the cluster range/time set
        members = [p for p in pts if cl["low"] - EPS <= p["price"] <= cl["high"] + EPS and p["time"] in set(cl["times"])]
        n_low = sum(1 for p in members if p["kind"] == "L")
        n_high = sum(1 for p in members if p["kind"] == "H")
        if not members or len(members) < min_points:
            continue  # below minimum cluster size: non-executable
        majority = max(n_low, n_high) / len(members)
        if majority < purity:
            continue  # cluster quality insufficiently pure: non-executable
        if ref_price is None:
            continue  # direction requires a reference price
        if ref_price < cl["low"]:
            direction = "SELL"   # cluster overhead = resistance
        elif ref_price > cl["high"]:
            direction = "BUY"    # cluster underneath = support
        else:
            continue             # price inside cluster at build: undefined side
        last_time = max(p["time"] for p in members)
        if direction == "BUY":
            prev = [t for t in hlabs if t["time"] < last_time]
            pred = prev[-1]["price"] if prev else None
        else:
            prev = [t for t in llabs if t["time"] < last_time]
            pred = prev[-1]["price"] if prev else None
        pad = pad_atr_mult * atr_value if atr_value else 0.0
        padded_low = cl["low"] - pad
        padded_high = cl["high"] + pad
        zones.append({
            "zone_id": f"AOI-{direction}@{padded_low:.2f}-{padded_high:.2f}@{available_from}",
            "family": "AOI", "direction": direction, "origin_tag": "AOI_CLUSTER",
            "origin_time": available_from, "origin_index": 0,
            "zone_low": padded_low, "zone_high": padded_high, "width": padded_high - padded_low,
            "eff_low": padded_low, "eff_high": padded_high,
            "raw_low": cl["low"], "raw_high": cl["high"], "pad_atr_mult": pad_atr_mult,
            "activated": True, "activation_time": available_from,
            "available_from": available_from,
            "predecessor_tjl1": pred,
            "predecessor_kind": "SWING_HIGH" if direction == "BUY" else "SWING_LOW",
            "extended": False, "sweep_time": None, "invalidated": False, "invalidation_time": None,
            "sweep_state": "NONE", "sweep_extreme": None, "sweep_start_time": None, "sweep_return_time": None,
            "aoi_points": len(members), "aoi_low_points": n_low, "aoi_high_points": n_high,
        })
    return zones, clusters, noise


def select_tjl1_target(zone, swing_highs, swing_lows, entry_time, confirm_lag=7200):
    """TJL2 target selection (owner amendment U11, 14 Dec 2026).

    Next structural TJL1 beyond the zone in the trade direction:
    - SELL: nearest confirmed swing low strictly below the ORIGINAL zone_low
      (highest such low), confirmed before entry (confirm_time =
      swing_time + confirm_lag <= entry_time).
    - BUY: nearest confirmed swing high strictly above zone_high (lowest such).
    Returns price or None (non-executable). Supersedes predecessor association
    for TJL2 only; QML keeps U4 predecessor association.
    """
    if zone["direction"] == "SELL":
        cands = [s["price"] for s in swing_lows
                 if s["price"] < zone["zone_low"] - EPS and s["time"] + confirm_lag <= entry_time]
        return max(cands) if cands else None
    cands = [s["price"] for s in swing_highs
             if s["price"] > zone["zone_high"] + EPS and s["time"] + confirm_lag <= entry_time]
    return min(cands) if cands else None


def arbitration_key(event_time, candle_close_time, activation_time, formation_time, zone_id):
    """U8-E deterministic ordering tuple."""
    return (event_time, candle_close_time, activation_time, formation_time, zone_id)


def calculate_volume(risk_money, sl_distance, tick_size, tick_value,
                     vol_min, vol_max, vol_step, max_volume_cap):
    """Volume from risk (§5.4). Returns (volume|None, reason)."""
    if sl_distance <= 0 or tick_size <= 0 or tick_value <= 0:
        return None, "INVALID_SL_DISTANCE_OR_TICK"
    loss_per_lot = (sl_distance / tick_size) * tick_value
    if loss_per_lot <= 0:
        return None, "INVALID_LOSS_PER_LOT"
    raw = risk_money / loss_per_lot
    vol = math.floor(raw / vol_step + 1e-9) * vol_step
    vol = min(vol, vol_max, max_volume_cap)
    vol = round(vol, 8)
    if vol < vol_min - EPS:
        return None, "BROKER_MIN_VOLUME_EXCEEDS_RISK_BUDGET"
    return vol, "OK"
