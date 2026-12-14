# BONZO L2 — Owner Strategy Decisions Register

**Authority:** This document is the authoritative register of owner-approved
BONZO L2 strategy decisions. Where any other strategy document disagrees with
this register, this register prevails until the owner amends it.

**Effective date of U1–U8 resolutions:** 14 December 2026
**Status of U1–U8:** OWNER-ADOPTED (owner decision, 14 December 2026)

**Companion knowledge document:** `.opencode/skills/bonzo-l2-strategy-understanding/SKILL.md`
(the installed strategy-understanding skill). The skill explains these decisions
for reasoning and interpretation; this register is the decision authority.

**Supersession record:** U1–U8 supersede the former "unresolved" status of the
corresponding specifications in the strategy skill (former §18 items U1–U8).
No earlier approved decision below is weakened or removed by U1–U8. Where a
resolution clarifies an earlier decision (notably U2 dual-classification
recording, U8-A invalidation trigger, U8-B extension locality), the
clarification is recorded inside the relevant U-entry.

**Diagram limitation (recorded honestly):** The owner's QML diagrams were not
present in the workspace when U1–U8 were adopted into documentation, and no
diagram detail has been inspected or verified in preparing this register. QML
geometry rests on the preserved diagram-defined anchor decisions and the U5
lifecycle adopted by the owner (see U5). No diagram content has been fabricated.

---

## Part A — Earlier approved decisions (preserved in full)

These decisions predate U1–U8, remain in force, and are not amended by them
except where a U-entry explicitly records a clarification.

| ID | Decision | Content |
| --- | --- | --- |
| D02 | TJL2 activation | A TJL2 becomes active only after its subsequent HH (bullish) / LL (bearish) structural confirmation. Availability begins at the H1 confirmation candle close (`created_ts + 1 hour`). |
| D03 | TJL2 extension geometry & sweep | Extension = 1.5× original zone width; total effective width = 2.5× original width. Sweep trigger: price crosses the relevant boundary with its wick and closes back on the defended side. (Locality/timing restrictions added by U8-B.) |
| D04 | Confirmation pivots & identities | M1 confirmation pivots use 2L/2R. M5 AOI structural pivots use 2L/2R. Both MSS and CHoCH qualify as confirmation types and retain separate identities. (Operational definitions added by U1/U2; dual-recording clarification in U2.) |
| — | Strict interior entry | Price must enter strictly inside a zone. Boundary-only touching is insufficient for interaction, confirmation, or eligibility. |
| — | Arbitration principle | Opportunity selection follows deterministic chronological arbitration. There is no arbitrary QML-over-TJL2 (or TJL2-over-QML) family priority. (Tie-breaking order specified by U8-E.) |
| — | Structural SL/TP principle | Stop-loss is structural (invalidation-based) and take-profit is the associated TJL1 structural objective. Fixed-point M6 SL/TP values are diagnostic-only, never the approved methodology. (Buffer formula added by U3; association rule added by U4.) |
| — | QML anchors (diagram-defined) | Bullish QML anchors to the earlier swing low shown in the owner's diagram. Bearish QML anchors to the earlier swing high shown in the owner's diagram. Generic Quasimodo definitions must not be substituted. |
| — | QML zone construction | QML zones use only the relevant wick. QML remains a distinct family and must not be converted into TJL2. |
| — | Project context (preserved, not a trading rule) | The BONZO project remains Python-first. Documentation adoption of U1–U8 does not authorize programming changes. |

Related earlier conventions preserved throughout: H1 structural pivots 1L/1R;
TJL2 zone geometry (bullish HL: bottom of body to wick low; bearish LH: top of
body to wick high); TJL1 as structural target levels (not entry zones); minimum
50% M5 engulfing body overlap with the relevant TJL2 zone; extended TJL2 zones
accept M5 engulfing confirmation only.

---

## Part B — Owner-adopted resolutions U1–U8 (effective 14 December 2026)

### U1 — Market Structure Shift (MSS)

- **Status:** OWNER-ADOPTED, effective 14 December 2026.
- **Definition:** An MSS occurs when a **completed candle closes beyond the
  latest confirmed opposing structural pivot** in the direction of the shift,
  **with directional displacement**.
  - *Bullish MSS:* a completed candle closes **above** the latest confirmed
    opposing swing high / lower high. The break candle's real body must be at
    least **50% of its total high–low range**.
  - *Bearish MSS:* a completed candle closes **below** the latest confirmed
    opposing swing low / higher low. The break candle's real body must be at
    least **50% of its total high–low range**.
- **Requirements:** wick-only penetration does not qualify; only confirmed
  pivots may be used; H1 uses 1L/1R pivots, M1 uses 2L/2R pivots; completed
  candles only; record timeframe, broken pivot identity, break-candle identity,
  direction, and timestamp. An MSS must not be confused with a CHoCH.
- **Rationale:** requiring a close beyond the opposing pivot *with* body
  displacement distinguishes a genuine structural shift from a marginal poke
  through structure.
- **Eligibility consequences:** a qualifying MSS is a distinct confirmation
  type (H1 trend-shift context and M1 confirmation). Wick-only breaks and
  low-displacement closes do not qualify as MSS.
- **Historical validation:** operational definition adopted by owner decision;
  any performance reliance requires historical validation (none claimed here).
- **Related earlier decisions:** D04 (separate MSS identity; M1 2L/2R pivots);
  H1 1L/1R pivot convention.

### U2 — Change of Character (CHoCH)

- **Status:** OWNER-ADOPTED, effective 14 December 2026.
- **Definition:** A CHoCH occurs when a **completed candle closes beyond the
  protected structural swing that maintained the previously established
  trend**, signalling a potential trend change.
  - *Bullish CHoCH:* prior context bearish; price closes **above the protected
    lower high**.
  - *Bearish CHoCH:* prior context bullish; price closes **below the protected
    higher low**.
- **Requirements:** wick-only penetration does not qualify; completed-candle
  close mandatory; **displacement is not mandatory** for CHoCH (contrast U1);
  the protected swing must be identifiable from the previously established
  structure; if the prior trend or protected swing cannot be identified
  reliably, record an **unclassified structural break** rather than certifying
  CHoCH. MSS and CHoCH remain separately identifiable. **If one event satisfies
  both definitions, record both classifications against the same underlying
  event; neither label replaces the other** (clarification of D04 identities).
  Apply independently to H1 context and M1 confirmation with their respective
  pivot conventions.
- **Rationale:** CHoCH marks the first failure of the swing that was protecting
  the old trend, so it can register earlier than a displacement-confirmed MSS;
  requiring an identifiable protected swing prevents labelling arbitrary breaks.
- **Eligibility consequences:** a qualifying CHoCH is a distinct confirmation
  type. Unidentifiable-trend breaks are recorded unclassified and do not
  certify CHoCH confirmation.
- **Historical validation:** as U1.
- **Related earlier decisions:** D04; U1 (contrast: displacement mandatory for
  MSS, not for CHoCH); U8-G (mixed context and protected swings).

### U3 — Structural Stop-Loss Geometry

- **Status:** OWNER-ADOPTED, effective 14 December 2026.
- **Definition:** SL placement is structural-invalidation based, referenced to
  the **effective** zone boundary (including any valid D03 extension):
  - Bullish TJL2: **below** the effective bullish zone's lower boundary.
  - Bearish TJL2: **above** the effective bearish zone's upper boundary.
  - Bullish QML: **below** the effective bullish QML zone's lower boundary.
  - Bearish QML: **above** the effective bearish QML zone's upper boundary.
  - Initial buffer: **`B = max(2 × spread, 0.10 × ATR(14, H1))`**, spread in
    price units, H1 ATR(14) on completed H1 candles only, added beyond the
    relevant distal boundary. Final prices must respect the instrument's valid
    price increment.
- **Broker-distance rule:** broker stop-distance restrictions must not cause
  the SL to be silently moved closer to the invalidation boundary. If a valid
  structural SL cannot be placed, the trade is **ineligible**.
- **Rationale:** the stop marks falsification of the reversal idea; the buffer
  absorbs ordinary spread/ATR-scale noise beyond the boundary without
  redefining invalidation.
- **Eligibility consequences:** orders whose structural SL (with buffer)
  cannot be validly placed are ineligible; fixed-point SL remains
  diagnostic-only.
- **Historical validation requirement:** **this buffer is an owner-adopted
  initial strategy parameter requiring historical validation; it is not a
  proven profitability optimum.**
- **Related earlier decisions:** structural SL principle (Part A); D03
  effective boundaries; U8-A effective-boundary invalidation.

> **Amendment record (U9, 14 Dec 2026):** For setups with a qualifying returned
> sweep, the SL reference in the table above is superseded by the actual sweep
> extreme (U9 below). The U3 buffer formula is unchanged. Unswept setups retain
> the zone-boundary reference. See U9 for the full rule and interpretation.

### U4 — TJL1 Target Association (structural predecessor association)

- **Status:** OWNER-ADOPTED, effective 14 December 2026.
- **Definition:** TJL1 association is by **structural predecessor** in the
  chronological swing sequence, using information available when the
  opportunity forms:
  - Bullish TJL2 → the relevant **preceding structural high**.
  - Bearish TJL2 → the relevant **preceding structural low**.
  - Bullish QML → the relevant **preceding structural high associated with its
    formation**.
  - Bearish QML → the relevant **preceding structural low associated with its
    formation**.
- **Rules:** (1) do not simply select the closest opposing TJL1; (2) do not use
  future pivots unavailable at opportunity formation; (3) preserve the
  associated TJL1 identity through extension and merging; (4) do not silently
  substitute another target; (5) if association is ambiguous, mark the
  opportunity **non-executable** pending clarification; (6) if multiple
  predecessor candidates exist, preserve their identities and document the
  selection rationale rather than inventing an undocumented priority.
- **Rationale:** predecessor association ties the objective to the structure
  that actually preceded the opportunity, avoiding hindsight target-picking.
- **Eligibility consequences:** ambiguous TJL1 association ⇒ non-executable,
  even if entry conditions otherwise qualify. Extension/merging never changes
  the associated TJL1 (merged components keep their own associations; see U6).
- **Historical validation:** association rule adopted by owner decision; any
  performance reliance requires historical validation.
- **Related earlier decisions:** TJL1-as-target principle (Part A); U6
  (preserved associations in merges); U5 (QML formation-associated predecessor).

### U5 — QML Formation and Lifecycle

- **Status:** OWNER-ADOPTED, effective 14 December 2026.
- **Definition:** The owner's diagram remains the authority for QML geometry.
  Anchors: bullish QML → earlier swing low shown in the owner's diagram;
  bearish QML → earlier swing high shown in the owner's diagram. The QML zone
  is constructed from **only the relevant wick**. QML remains a distinct zone
  family and must not be converted into TJL2.
- **Lifecycle:** (1) identify the diagram-defined anchor; (2) track the
  subsequent structural sequence; (3) wait for the qualifying opposing H1 MSS
  or CHoCH (per U1/U2); (4) certify the QML only after that qualifying
  completed H1 candle; (5) availability begins at the confirmation candle
  close; (6) preserve anchor identity, zone geometry, formation event, and
  associated TJL1; (7) apply the U8-A invalidation rule.
- **Constraints:** do not invent additional intermediate swing requirements or
  substitute generic QML definitions for the owner's diagram.
- **Limitation (explicit):** the diagrams were not present in the workspace
  when this register was prepared and have not been inspected for this
  adoption. Geometric details beyond the anchor rule, wick-only construction,
  and the lifecycle steps above are therefore recorded as **limited to the
  owner's diagram authority**; they must not be fabricated. When the diagrams
  are available, they govern.
- **Rationale:** certification only after the opposing H1 shift prevents
  treating an anchored area as a confirmed reversal level before the market
  has actually shifted.
- **Eligibility consequences:** a QML is eligible only after step-4
  certification and from its availability time; pre-certification anchored
  areas are candidates, not active zones.
- **Historical validation:** lifecycle adopted by owner decision; diagram
  details subject to owner-diagram verification.
- **Related earlier decisions:** QML anchor and wick-only decisions (Part A);
  U1/U2 (qualifying shifts); U4 (formation-associated TJL1); U8-A/U8-D.

### U6 — Zone Merging (conservative)

- **Status:** OWNER-ADOPTED, effective 14 December 2026.
- **Definition:** A merge is permitted **only when all** of the following hold:
  same family; same directional bias; price intervals overlap by a positive
  amount; lifecycle states compatible; component identities and source records
  preservable.
- **Prohibited merges:** TJL2 with QML; bullish with bearish zones; zones that
  only touch at a boundary; zones with incompatible lifecycle states.
- **Merged geometry & identity:** lower boundary = minimum component lower
  boundary; upper boundary = maximum component upper boundary; all component
  zone IDs and original geometries preserved; merged availability begins at
  the **latest** component activation time; each component's TJL1 association
  preserved; if predecessor associations disagree or cannot be reconciled, no
  executable merged opportunity is created.
- **Rationale:** conservative merging prevents manufactured super-zones while
  preserving auditability of every component.
- **Eligibility consequences:** merged opportunities honour the latest
  activation time (consistent with the earlier activation-timing rule);
  irreconcilable TJL1 associations block merged execution. Boundary-touching
  zones never merge (consistent with strict-interior entry).
- **Historical validation:** merging rule adopted by owner decision; any
  performance reliance requires historical validation.
- **Related earlier decisions:** strict-interior entry and chronological
  arbitration (Part A); the earlier merged-zones-respect-activation principle
  is restated precisely by this U6 rule (latest component activation governs);
  U4; U8-D (no cross-family merging).

### U7 — AOI Configuration

- **Status:** OWNER-ADOPTED (initial configuration), effective 14 December 2026.
- **Adopted configuration:**

  | Parameter | Adopted value |
  | --- | --- |
  | Timeframe | M5 |
  | Structural pivots | 2L/2R |
  | Algorithm | DBSCAN |
  | Distance metric | Pairwise square-root ATR-normalized distance |
  | Epsilon | 0.50 |
  | Minimum samples | 2 |

- **Additional rules:** only information available at decision time may
  influence AOI membership; underlying structural points are retained; noise
  points are recorded rather than silently discarded; AOI is contextual
  information, **not** an independent trade generator and **not** a mandatory
  entry filter at this stage; a qualifying TJL2/QML and its confirmation rules
  remain essential.
- **Recorded ambiguity:** the adopted text names the metric ("pairwise
  square-root ATR-normalized distance") but does not state the ATR lookback
  used for that normalization. No value is invented here; owner clarification
  is required on that single parameter.
- **Rationale:** evaluated configuration adopted as a starting point so AOI
  context is reproducible rather than ad hoc.
- **Eligibility consequences:** AOI presence/absence never creates, blocks, or
  confirms an opportunity by itself.
- **Historical validation requirement:** **adopted initial configuration
  requiring historical validation; parameters are not claimed proven optimal.**
- **Related earlier decisions:** D04 (M5 2L/2R pivots); AOI-as-context principle.

### U8 — Invalidation, Extension, Overlap and Arbitration

- **Status:** OWNER-ADOPTED, effective 14 December 2026.

**A. Invalidation (completed H1 closes only).** Bullish zone: invalidated when
an H1 candle **closes below** the effective lower boundary. Bearish zone:
invalidated when an H1 candle **closes above** the effective upper boundary.
Wick penetration alone does not invalidate. Invalidated zones cannot
reactivate; a new structural formation creates a new zone identity. The
effective boundary includes any valid D03 extension.

**B. D03 extension locality.** D03 geometry preserved (extension 1.5× original
width; total effective width 2.5×; wick-cross + close-back sweep). Additional
restrictions: extension detection is chronological and live, never
retroactively inferred from historical candles before zone availability; a
completed H1 candle is required to certify extension; the sweep must occur
during actual interaction with that particular available zone; a crossing
before zone availability cannot extend it; **at most one D03 extension per
zone** — no repeated or compounding extensions; original and extended
boundaries preserved independently.

**C. Re-extension.** A zone cannot be extended a second time.

**D. TJL2/QML overlap.** TJL2 and QML stay independent; never merge across
families; each zone keeps its identity, lifecycle, predecessor, and target. If
price enters an overlapping area, record both interactions and evaluate each
zone against its own confirmation rules. No arbitrary QML-over-TJL2 priority.
Competing opportunities are preserved until deterministic arbitration.

**E. Simultaneous events / tie-breaking (deterministic order):** (1) event
timestamp; (2) candle close timestamp; (3) zone activation timestamp;
(4) structural formation timestamp; (5) stable zone ID as final tie-breaker.
If two opportunities are genuinely simultaneous and cannot be distinguished,
record them as competing rather than inventing a winner.

**F. Opportunity arbitration.** Separate zone identities remain separate
opportunities; repeated processing of the same confirmation event must not
create duplicate trades; for competing same-direction opportunities select the
**earliest eligible** opportunity; preserve complete event history;
opposite-direction opportunities from the same unresolved event must not both
execute.

**G. Mixed H1 structure.** Do not force a bullish/bearish classification when
confirmed evidence conflicts. Preserve the most recent confirmed structural
events. Maintain the established trend only while its protected swing remains
intact; record CHoCH when the protected swing breaks (U2). If no reliable
trend can be established, classify context as **mixed/uncertain**. Mixed
context does not automatically invalidate all zones; individual zone lifecycle
rules (U8-A) still apply.

- **Rationale:** completed-close invalidation + live-only, single extension
  keep zone lifecycles causal and auditable; deterministic ordering removes
  discretionary winner-picking; mixed-context honesty prevents forcing trend
  labels onto conflicting evidence.
- **Eligibility consequences:** wick-only breaches neither invalidate nor
  extend; pre-availability crossings cannot extend; second extensions are
  prohibited; invalidated zones are permanently ineligible (new formation =
  new identity); simultaneous indistinguishable claims stay competing, not
  executed by invented priority.
- **Historical validation:** rules adopted by owner decision; performance
  reliance requires historical validation.
- **Related earlier decisions:** D02/D03 (geometry preserved; locality added);
  strict-interior entry; chronological arbitration principle; TJL2/QML
  distinctness; U2 protected swings; U6 merging constraints.

---

### U9 — Sweep-Based Stop-Loss (owner update, 14 December 2026)

- **Status:** OWNER-ADOPTED, effective 14 December 2026 (later same-day owner
  directive). This entry amends U3 SL placement for swept setups only; all
  other U1–U8 rules stand.
- **Rule:** When a zone is swept and the sweep returns, the SL is placed beyond
  the **actual sweep extreme** (not the ordinary zone boundary, not a fixed
  distance):
  - Bullish: `SL = sweep_low − B`, where sweep_low is the lowest low of the
    qualifying sweep sequence and `B = max(2 × spread, 0.10 × ATR(14, H1))` (U3).
  - Bearish: `SL = sweep_high + B` (highest high of the sequence).
- **Sweep qualification (completed H1 candles, chronological, no lookahead):**
  a strict wick crossing beyond the **original** outer boundary starts a sweep
  (boundary touch is not a sweep); the sequence remains permissible only while
  price stays within the permitted 2.5× effective boundary (original ∓ 1.5W);
  a completed H1 close back on the defended side satisfies the return
  condition (existing D03) and certifies the extension (once). The extreme
  across all candles in the sequence is recorded and **immutable** after return.
- **Excessive sweeps:** any wick beyond the permitted 2.5× boundary makes the
  setup **invalid forever** — recorded, never clamped to the boundary, and never
  executable through a later confirmation.
- **Sequencing:** a sweep alone is not an entry. Confirmation (M1 MSS/CHoCH or
  permitted M5 engulfing) must close **at or after the sweep-return H1 close**;
  earlier confirmations are rejected for that setup and never retroactively
  validate it. While a sweep is in progress (not yet returned), no confirmation
  qualifies.
- **Interpretation adopted (recorded for owner ratification):** sweep-based SL
  applies to setups that actually swept and returned. Unswept setups retain the
  U3 effective zone-boundary SL. During an active sweep sequence, U8-A
  invalidation is judged against the permitted 2.5× boundary (this is what
  allows multi-candle sweep sequences to exist); outside a sequence U8-A is
  unchanged. If the owner intends a sweep to be mandatory for *every* entry,
  that is a further decision not assumed here.
- **Missing data:** a RETURNED setup whose extreme cannot be established is
  non-executable; there is no silent fallback to the zone-boundary stop for
  swept setups. Risk/volume/margin/RR are always recalculated from the final
  sweep-based SL distance; broker minimums exceeding the risk budget reject.
- **Rationale:** the sweep extreme is where the defending structure was actually
  tested and held; stopping beyond it respects the demonstrated invalidation
  point of the returned sweep rather than an arbitrary boundary.
- **Eligibility consequences:** EXECUTED setups are classified by SL basis
  (sweep-extreme vs zone-boundary) in all records; excessive/in-progress sweeps
  block execution; U4 target selection is unchanged.
- **Historical validation requirement:** same-window comparison (stored-depth
  replay, sim assumptions in validation records) showed fewer trades with wider
  average stops under sweep SL; no profitability conclusion is drawn. Parameters
  remain subject to historical validation like U3/U7.
- **Related earlier decisions:** U3 (buffer, amended reference), D03/U8-B
  (extension geometry/locality — sweep return certifies the single extension),
  U8-A (invalidation, clarified during sequences), U4 (target unchanged),
  U1/U2 confirmation definitions unchanged.

---

### U10 — AOI as a Tradable Family (owner amendment, 14 December 2026)

- **Status:** OWNER-ADOPTED amendment, effective 14 December 2026. Supersedes
  the U7 statement that AOI is context-only; supersedes nothing else. QML
  remains non-executable (R1). TJL2 rules unchanged.
- **Zone definition:** DBSCAN clusters (U7 configuration) over M5 2L/2R
  structural points. **Direction by location relative to current price**
  (owner correction, 14 Dec 2026): a cluster **above** price is resistance →
  SELL proposal and can never be a BUY; a cluster **below** price is support →
  BUY proposal; price inside the cluster at build time → undefined, skipped.
  Point-kind purity remains only a quality filter. Zone span = cluster
  point-price range. Direction is additionally enforced at entry by approach
  side (overhead approached from below = SELL only; underneath approached
  from above = BUY only; mismatches skipped/journalled).
- **Adopted V2 parameters (gated by historical validation, see below):**
  minimum 4 points per cluster; direction purity ≥ 0.75; **dual confirmation**
  required (both an M1 MSS/CHoCH leg *and* an M5 engulfing leg with ≥50%
  zone-span overlap, each after strict-interior entry; neither leg alone
  qualifies). ATR lookback for the distance metric remains R2-proposed (14).
- **SL/TP:** SL beyond the cluster's distal boundary ± U3 buffer (AOI zones do
  not participate in the TJL2 sweep lifecycle, so the zone-boundary basis
  applies); TP = U4 predecessor (last H1 opposing swing before the cluster's
  latest point). Ambiguous/missing predecessor ⇒ non-executable.
- **Lifecycle:** AOI zones are rebuilt hourly from trailing M5 points;
  identity = family/direction/range/availability snapshot. Invalidated TJL2
  rules do not carry over; a cluster that disappears on rebuild simply ceases
  to be tradable. AOI never merges with TJL2 or QML; arbitration vs TJL2 is
  chronological (U8-E), no family priority. One execution per AOI zone ID.
- **Historical-validation gate (evidence):** untightened AOI (min 2, M1-only)
  failed badly (703 trades, PF 0.849); V1 tightening (min 4/purity .75/M1-only)
  still failed (AOI PF 0.875); **V2 (min 4/purity .75/dual) passed the
  pre-set gate** — AOI subset 40 trades, PF 1.203, expectancy +$8.36, combined
  PF 1.265 vs 1.222 TJL2-only sweep baseline; V3 (min 6/purity 1.0/dual) failed
  on activity/sign (9 trades, PF 0.96). **Location-direction correction +
  widened-span experiments (14 Dec 2026):** direction is by location vs price
  (overhead=SELL, underneath=BUY). Location-V2 gave AOI PF 2.636 but only 19
  trades (below the ≥20 gate; profit concentrated in 2 trades); padding spans
  0.25x/0.5x/1.0xATR(14,M5) all failed the gate (AOI PF 0.954/0.783/0.337)
  despite halving pass-throughs — 79.6% of AOI episodes exit with no
  confirmation leg. **Owner override (14 Dec 2026):** AOI execution enabled
  with raw (unpadded) location-V2 clusters despite the 19-trade gate miss —
  owner accepted the thin-sample/concentration risk explicitly. Detection/context
  continues for non-qualifying clusters. V2 params remain the
  fallback configuration if re-enabled by a future passing variant — still
  subject to ongoing validation; short-window (~102-day M1 depth) simulation
  evidence is not a profitability proof.
- **Related decisions:** U7 (clustering configuration, role amended), U1/U2
  (M1 legs), U3 (buffer), U4 (predecessor), U8-E/F (arbitration/duplicates).

---

### U11 — TJL2 Target = Next Structural TJL1 Beyond the Zone (owner update, 14 December 2026)

- **Status:** OWNER-ADOPTED amendment, effective 14 December 2026. Supersedes
  U4 predecessor association **for TJL2 only** (QML keeps U4 predecessor; AOI
  keeps predecessor per U10).
- **Rule:** For a TJL2 opportunity, the associated TJL1 is the **next confirmed
  structural swing beyond the zone in the trade direction**, using only swings
  confirmed before entry: SELL → nearest swing low strictly below the original
  zone lower boundary; BUY → nearest swing high strictly above the original
  zone upper boundary. If none exists, the opportunity is non-executable.
  Rationale (owner): the predecessor can sit on the wrong side of entry
  (e.g. 3715.85 above a SELL entry at 3710.72) and reject otherwise valid
  swept/confirmed entries; the next beyond-zone level always lies in the
  trade direction from the zone.
- **Validation evidence:** TJL2-only replay, identical data/assumptions:
  predecessor targets gave boundary PF 1.158/net +$1,465/DD $1,271 and sweep
  PF 1.222/net +$1,813/DD $1,181; next-beyond-zone targets give boundary
  PF 1.194/net +$720/DD $403 and sweep PF 1.141/net +$438/DD $450, with win
  rates 64% (vs 38–40%) and average RR ~1.0 (vs ~3.0). Smoother equity, lower
  total net in this ~102-day window — recorded honestly; rule stands by owner
  decision, not by performance claim.
- **Related decisions:** U4 (amended for TJL2), U11 supersedes predecessor
  selection only; SL rules unchanged (U3/U9).

---

## Part C — Residual ambiguities (explicitly not invented)

1. **Owner QML diagrams** were not available in the workspace for this adoption;
   diagram-only geometric details beyond U5's anchor/wick/lifecycle statements
   remain governed by the diagrams and must not be fabricated (see U5 limitation).
2. **AOI normalization ATR lookback** is not stated in the adopted U7 text
   (metric named only). Requires owner clarification; no value assumed.
3. **Pivot tie handling** (equal highs/lows under 1L/1R, 2L/2R) is not specified
   by U1–U8 or earlier decisions. Requires owner clarification.
4. **M5 ≥50% engulfing-overlap applicability to QML zones:** the established
   50% rule is stated for TJL2 zones; U8-D requires each family to be evaluated
   under its own confirmation rules without stating a QML overlap threshold.
   Requires owner clarification before any QML engulfing threshold is asserted.
5. **Sweep-SL scope (interpretation recorded in U9):** adopted reading is that
   sweep-based SL applies to swept-and-returned setups, while unswept setups
   retain the U3 zone-boundary SL. If a sweep is intended as mandatory for every
   entry, owner confirmation is required; until then the preserved-path reading
   stands. The during-sequence U8-A boundary (permitted 2.5×) is likewise an
   explicit interpretation.

No other ambiguity was introduced by U1–U8; items 1–4 are pre-existing gaps
carried forward honestly rather than filled by assumption.

---

## Part D — Consistency statement

- MSS (U1) and CHoCH (U2) are distinct definitions with distinct requirements
  (displacement mandatory vs not mandatory); dual recording of a single event
  satisfying both does not merge their identities.
- D02, D03 geometry, and D04 are preserved; U8-B restricts *when* D03 may be
  detected/certified without altering its geometry or sweep definition.
- Structural SL (U3) references effective boundaries, consistent with U8-A
  invalidation on the same effective boundaries; no contradiction.
- TJL1 predecessor association (U4) is preserved through extension (U8-B) and
  merging (U6); ambiguous association blocks execution rather than inviting
  substitution.
- TJL2 and QML never merge (U6, U8-D); QML lifecycle (U5) certifies only via
  qualifying H1 MSS/CHoCH (U1/U2).
- AOI (U7) is contextual only and never a mandatory entry filter.
- Fixed-point M6 SL/TP remains diagnostic-only throughout.
