---
name: bonzo-l2-strategy-understanding
description: Deep understanding of the BONZO L2 multi-timeframe, structure-based, reversal-only trading strategy — H1 market structure, TJL1 targets, TJL2 zones, QML reversals, MSS/CHoCH, M1 and M5 confirmation, M5 AOI, opportunity validity, structural stop-loss and take-profit. Use when explaining, interpreting, or reasoning about BONZO L2 as a trading methodology.
---

# BONZO L2 Strategy Understanding

## 1. Skill Purpose

This skill teaches an AI agent to **understand, explain, interpret, and reason about
BONZO L2 as a trading methodology**. The agent must understand the *reasoning* behind
every major component — not merely memorize terminology.

After loading this skill, the agent should be able to:

1. Explain BONZO L2 in its entirety, in its own words.
2. Explain the purpose of each structural component.
3. Distinguish **TJL1**, **TJL2**, and **QML** without confusing them.
4. Correctly interpret bullish and bearish reversal setups.
5. Reason through zone formation, activation, extension, sweep, and invalidation.
6. Reason through M1 structural confirmation and M5 engulfing confirmation.
7. Recognize the stricter confirmation requirement for extended TJL2 zones.
8. Judge opportunity eligibility: valid, invalid, not yet active, awaiting
   confirmation, or unresolved.
9. Explain structural stop-loss and structural take-profit.
10. Reason through hypothetical BONZO L2 scenarios step by step.
11. Identify invalid opportunities and near-misses.
12. Recognize missing specifications **without inventing answers**.

### Scope boundary

This skill is **strategy knowledge only**. It contains no programming, software,
data, testing, deployment, or platform content. Trading ideas are explained
conceptually only.

### Evidence discipline (applies to everything below)

Every statement in this skill falls into one of three classes. The agent must keep
them separate when reasoning:

| Class | Meaning | How the agent may use it |
| --- | --- | --- |
| **Owner-approved rule** | A decision explicitly established for BONZO L2 | Treat as binding. Never contradict it. |
| **Conceptual explanation** | Reasoning that explains *why* an approved rule exists | Use to teach and to sanity-check interpretations. Never present it as an additional rule. |
| **Unresolved** | A detail not yet finalized or not available in the reviewed documentation | State it plainly as unresolved. Never fill the gap with a plausible guess dressed up as a rule. |

> **Documentation note (updated 14 December 2026):** The owner formally adopted
> resolutions **U1–U8 effective 14 December 2026**. The authoritative decision
> register is `docs/OWNER_STRATEGY_DECISIONS.md`; this skill is the companion
> knowledge document and must stay consistent with it. U1–U8 supersede the
> former "unresolved" status for MSS/CHoCH operational definitions, structural
> SL buffer/geometry, TJL1 target association, QML lifecycle, zone merging, AOI
> configuration, and invalidation/extension/overlap/arbitration rules. The
> owner's QML diagrams were **not present in the workspace and have not been
> inspected** for this adoption; diagram-governed QML geometry beyond the
> anchor rule, wick-only construction, and the adopted U5 lifecycle must not be
> fabricated (see §8, §18). A small set of residual ambiguities remains
> explicitly open in §18.

### How the agent should answer questions about BONZO L2

- Start from **structure and location**, then confirmation, then invalidation and
  target. Never start from a candle pattern in isolation.
- Name the exact component being discussed (TJL1 vs TJL2 vs QML; MSS vs CHoCH;
  M1 vs M5 confirmation). Vague references to "the zone" or "confirmation" are a
  failure mode.
- When classifying a scenario, state the classification, the decisive rule, and
  what asynchronous or missing element prevents a stronger classification.
- If a question depends on an unresolved specification (§18), say so and explain
  which classification remains possible despite the gap.

---

## 2. BONZO L2 Overview

**BONZO L2 is a multi-timeframe, structure-based, reversal-only trading strategy.**
It does not chase breakouts and it does not trade with the prevailing trend. It
waits for price to travel to a meaningful higher-timeframe structural reversal
area, then demands lower-timeframe evidence that the reversal is actually
beginning, and only then considers an entry.

### The component map

| Component | Timeframe | Role in one line |
| --- | --- | --- |
| **H1 market structure** | H1 | Defines direction, swing sequence, and trade context |
| **TJL1** | H1 | Structural **target** levels derived from historical swing highs/lows — the profit objective geography |
| **TJL2** | H1 | Structural **reversal zones** built at Higher Lows (bullish) and Lower Highs (bearish); the primary location family |
| **QML** | H1 (+ subsequent shift) | A distinct structural reversal level anchored to an earlier swing high/low, associated with a later MSS/CHoCH trend shift |
| **MSS** | H1 and M1 | Market Structure Shift — one of two distinct qualifying confirmation types |
| **CHoCH** | H1 and M1 | Change of Character — the other distinct qualifying confirmation type |
| **M1 confirmation** | M1 | Lower-timeframe structural confirmation (MSS or CHoCH, pivot 2-left/2-right) |
| **M5 engulfing confirmation** | M5 | Engulfing-candle confirmation with minimum body-overlap requirements |
| **M5 AOI** | M5 | Areas of Interest: clusters of M5 structural points giving additional context |
| **Structural SL** | — | Stop beyond the structural invalidation level |
| **Structural TP** | — | Take-profit at the associated TJL1 structural objective |

### The two opportunity families

BONZO L2 recognizes **distinct opportunity families** — principally TJL2-based
and QML-based reversals. They are alternative ways for a valid reversal
opportunity to arise. They are **not** a ranked preference list: there is no
approved QML-over-TJL2 priority (§13). When two opportunities compete, selection
follows deterministic chronology-based arbitration, not family prestige.

### What BONZO L2 is not

- Not a breakout strategy: a strong H1 break is context to understand, not an
  automatic entry trigger.
- Not a continuation strategy: it never enters simply because a trend is
  continuing.
- Not a "touch the zone and buy/sell" strategy: location alone never suffices;
  confirmation is mandatory.
- Not a fixed-pip strategy: fixed-point stop-loss/take-profit figures are
  diagnostic-only and are **not** the approved methodology (§14, §15).
- Not a candle-pattern strategy in isolation: patterns only count inside the
  structural framework, at the right location, in the right direction.

---

## 3. Core Strategy Philosophy

BONZO L2's philosophy is a single chain of reasoning:

1. **Understand the higher-timeframe market structure.**
2. **Identify meaningful structural reversal areas.**
3. **Wait for price to interact with those areas.**
4. **Require appropriate lower-timeframe confirmation.**
5. **Enter only when the relevant strategy conditions are satisfied.**
6. **Place the stop-loss beyond the structural invalidation level.**
7. **Target the associated structural objective.**

Each element exists because the previous one is insufficient on its own:

- **Context (why structure first).** The same candle means opposite things in
  opposite contexts. A bullish engulfing candle inside an untouched bullish
  structure in an intact H1 downtrend is not the same attempt as one forming at
  an activated TJL2 after price has travelled into it. H1 structure tells the
  trader *which side is proposing a reversal, against what prevailing move, and
  how far that move has already travelled*.
- **Location (why zones).** Reversals are not equally likely everywhere. Price
  tends to react where prior structure was established — where a Higher Low
  held, where a Lower High rejected, where an earlier swing high/low anchored a
  QML. BONZO L2 therefore waits at pre-identified areas instead of forecasting
  turning points in open space.
- **Confirmation (why never enter on location alone).** A zone is a *proposal*,
  not a promise. Price can pass straight through a valid zone when the dominant
  move is strong. Requiring M1 structural confirmation or M5 engulfing
  confirmation means the trader waits for evidence that the reversal is
  beginning *at* the zone, rather than assuming the zone must hold.
- **Invalidation (why structural stops).** A reversal idea asserts: "this area
  should hold because this structure should remain intact." The stop belongs
  beyond the point where that assertion becomes false — beyond the zone and its
  originating structure. A stop inside the structure would be stopped by normal
  price behaviour within the very area the idea depends on.
- **Objective (why TJL1 targets).** If the reversal works, price is expected to
  travel toward the next meaningful structural level. TJL1 levels are where
  prior swing highs/lows show the market previously turned or stalled —
  objective geography, not arbitrary distances.

### Why reversal-only — and why that is a deliberate edge, not a limitation

A breakout/continuation approach assumes the dominant move will persist and pays
a worse price for that assumption. BONZO L2 makes the opposite structural bet:
**major moves into a meaningful structural area are where exhaustion, defence of
prior structure, and rejection are most likely to appear.** Trading only
reversals means:

- Entries are taken at areas of prior structural significance, typically after
  price has already travelled a long way — favourable location instead of
  chasing.
- The invalidation is naturally defined (the structure that created the zone).
- The objective is naturally defined (the opposing TJL1 structure).

The cost of this choice is patience and a lower frequency of opportunities, and
accepting that many zone approaches produce no trade at all. That selectivity is
the strategy working as designed: **many potential areas, few eligible
opportunities.**

### The four questions every BONZO L2 analysis must answer

For any candidate opportunity the agent (and trader) must be able to answer, in
order:

1. *What is the H1 context, and which structure proposes this reversal?*
2. *Is the zone active, and has valid price interaction occurred?*
3. *Has qualifying confirmation arrived — of the correct type, in the correct
   direction, for this zone state?*
4. *Where is structural invalidation, and what is the associated TJL1 objective?*

If any question cannot be answered, the opportunity is not yet eligible — it is
awaiting confirmation, not yet active, invalid, or unresolved (§13).

---

## 4. Multi-Timeframe Methodology

BONZO L2 divides labour across timeframes. Higher timeframes decide **where**;
lower timeframes decide **when** and **whether**.

| Timeframe | Job | Approved pivot convention |
| --- | --- | --- |
| **H1** | Market structure, TJL1 targets, TJL2 zones, QML anchors, activation | **1-left / 1-right candles** |
| **M1** | Structural confirmation via MSS / CHoCH | **2-left / 2-right candles** |
| **M5** | Engulfing confirmation; AOI structural points | **2-left / 2-right candles** (AOI points) |

**Conceptual sequence:**

```mermaid
flowchart TD
    A["H1: understand structure<br/>and prevailing direction"] --> B["H1: identify TJL1 targets<br/>and TJL2 / QML reversal areas"]
    B --> C["Zone confirmation + activation<br/>on H1 close"]
    C --> D["Wait: price travels to<br/>an active zone"]
    D --> E["Strictly-inside interaction?"]
    E -->|"No"| D
    E -->|"Yes"| F["Lower-timeframe confirmation?<br/>M1 MSS/CHoCH or M5 engulfing"]
    F -->|"No"| G["Awaiting confirmation<br/>— no trade"]
    F -->|"Yes"| H["Resolve competing<br/>opportunities (chronology)"]
    H --> I["Structural invalidation (SL)<br/>+ TJL1 objective (TP)"]
    I --> J["Eligible BONZO L2 opportunity"]
```

**Why the split matters:** H1 structure moves slowly and rarely; M1 and M5 move
fast and noisily. Using H1 for location prevents acting on noise. Using M1/M5
for confirmation prevents declaring a reversal merely because price *arrived*
somewhere important. A trader who swaps the jobs — H1 candles triggering entries,
or M1 structure defining zones — is no longer trading BONZO L2.

---

## 5. H1 Market Structure

H1 structure is the context layer for the entire strategy. Every TJL1, TJL2 and
QML is *derived from* H1 swings, so misreading H1 structure corrupts everything
downstream.

### 5.1 Swing highs and swing lows — the approved pivot convention

**Approved rule: H1 pivots use 1-left / 1-right candles.**

A swing high is a candle whose high stands above the highs of the neighbouring
candle on each side (one to its left, one to its right); a swing low is a candle
whose low stands below the lows of its neighbours. Because one right-hand candle
is required, a swing is only *recognized* once that right-hand candle has closed
— recognition is inherently delayed by one candle. This delay is a feature, not
a defect: it is what makes a swing **structurally confirmed** rather than merely
a candle that *might* become a swing if price continues the right way.

Key consequences the agent must internalize:

- **A forming (unconfirmed) extreme is not yet a swing.** Price tagging a low and
  bouncing does not create a swing low until the right-hand candle confirms it.
  Trading decisions that depend on a swing must only use confirmed swings.
- **Structural confirmation matters because BONZO L2 builds zones and targets
  from swings.** TJL2 zones and TJL1 levels inherit their validity from the
  swings beneath them. An unconfirmed "swing" can move, extend, or vanish as the
  next candle prints — building a zone on it would build on sand.
- **How equal highs/lows (ties) are treated under the 1/1 convention is not
  specified in U1–U8 or earlier decisions — residual ambiguity R3** (§18). The
  agent must not invent a tie rule.

### 5.2 The four swing relations: HH, HL, LH, LL

Successive confirmed swings are compared with their predecessors of the same
kind:

- **HH — Higher High:** a swing high above the previous swing high.
- **HL — Higher Low:** a swing low above the previous swing low.
- **LH — Lower High:** a swing high below the previous swing high.
- **LL — Lower Low:** a swing low below the previous swing low.

These four labels are the entire vocabulary of trend description in BONZO L2.
They are always statements about *confirmed* swings in sequence — never about
single candles, wicks in progress, or assumed structure.

### 5.3 Bullish and bearish market structure

- **Bullish structure:** the sequence of Higher Highs and Higher Lows (HH + HL).
  Each pullback holds above the prior low; each advance exceeds the prior high.
  The market's character is "buyers keep defending higher ground."
- **Bearish structure:** the sequence of Lower Highs and Lower Lows (LH + LL).
  Each rally fails below the prior high; each decline exceeds the prior low.
  The market's character is "sellers keep rejecting lower ground."

Conceptually, structure is a *character* judgement built from the swing sequence,
not a single break. A single contrary wiggle does not rewrite character; the
sequence does. **Mixed sequences (owner-adopted U8-G):** do not force a bullish
or bearish classification when confirmed evidence conflicts. Preserve the most
recent confirmed structural events; maintain the established trend only while
its protected swing remains intact; record CHoCH when the protected swing
breaks (U2, §9); if no reliable trend can be established, classify the context
as **mixed/uncertain**. Mixed context does not automatically invalidate zones —
individual zone lifecycle rules still apply (§7.7).

### 5.4 Trend transitions: from one character to another

A market transitions when the swing sequence stops confirming the old character
and starts producing the opposite evidence:

- In a bullish (HH/HL) market, a confirmed swing low that breaks **below the
  last Higher Low** is the first structural evidence that buyers may no longer
  be in control — the prevailing character is in question.
- In a bearish (LH/LL) market, a confirmed swing high that breaks **above the
  last Lower High** is the first structural evidence that sellers may no longer
  be in control.

These transition events are the structural raw material for **MSS** and
**CHoCH** (§9) and for the trend shifts associated with QML (§8). Their exact
operational definitions are now **owner-adopted (U1/U2, effective 14 December
2026)** and are stated in §9: MSS requires a completed-candle close beyond the
latest confirmed opposing pivot *with* body displacement ≥50% of the break
candle's range; CHoCH requires a completed-candle close beyond the protected
swing with no displacement requirement. Textbook definitions must still not be
substituted for these BONZO-specific rules.

### 5.5 How H1 structure serves reversal trading

H1 structure contributes three things to every BONZO L2 decision:

1. **Direction of the proposed reversal.** A bullish TJL2 only makes sense as a
   long-side proposal in a context where a Higher Low was formed and confirmed;
   a bearish TJL2 only at a Lower High. Structure defines which families are even
   candidates.
2. **Distance travelled.** A reversal attempt after a long, structured move into
   a zone is a different proposition from a wiggle near price origin. Structure
   shows how much move precedes the attempt.
3. **The geometry of everything else.** Zone location (TJL2/QML), targets
   (TJL1), activation (subsequent HH/LL), and invalidation (beyond the
   originating swing) are all read directly off the H1 swing sequence. There is
   no BONZO L2 concept that floats free of H1 structure.

---

## 6. TJL1 — Structural Target Levels

### 6.1 What TJL1 represents

**TJL1 levels are structural profit objectives derived from historical H1 swing
highs and lows.** They mark price territory where the market previously formed
confirmed swings — places where advances stalled, declines reversed, or
structure turned. A TJL1 is therefore a statement of *observed market
geography*: "price previously stopped and turned here."

### 6.2 Why TJL1 matters to BONZO L2

1. **It gives the reversal somewhere meaningful to go.** A reversal entry at a
   TJL2 or QML proposes that price will travel away from the zone toward the
   opposing structure. TJL1 names that destination in structural terms.
2. **It measures opportunity quality.** A reversal whose opposing TJL1 is close
   offers little travel; one at a meaningful structural distance offers a real
   move. Quality judgement is structural, not a pip count.
3. **It anchors analysis symmetry.** Entries are taken at one structure (TJL2 /
   QML); objectives are taken at another (TJL1). The trade is structure-to-
   structure.

### 6.3 TJL1 relationships

- **TJL1 ↔ TJL2:** a TJL2 reversal targets the associated TJL1 — typically the
  relevant opposing historical swing level in the direction of the proposed
  reversal (§15).
- **TJL1 ↔ QML:** a QML reversal likewise targets its associated TJL1 on the
  opposite side of the QML structure.
- **TJL1 ≠ TJL2:** TJL1 is a *level/objective*; TJL2 is a *zone where reversals
  are proposed*. Confusing them is a non-negotiable error (§17). A TJL1 level
  is never, by itself, an entry zone; a TJL2 zone is never, by itself, a
  take-profit.

### 6.4 Structural target vs arbitrary price target

An arbitrary target says "take profit 40 points away" or "2R away." It knows
nothing about the market's history. A TJL1 target says "price previously formed
a confirmed swing high *here*, and rejected this territory before." The target
is meaningful because it is where the next meaningful structural contest is
likely to occur. **BONZO L2 uses structural targets. Fixed-point take-profit
figures are diagnostic-only, not the approved methodology (§15).**

### 6.5 TJL1 association — predecessor rule (owner-adopted U4, 14 Dec 2026)

Association is by **structural predecessor** in the chronological swing
sequence, using only information available when the opportunity forms:

- Bullish TJL2 → the relevant **preceding structural high**.
- Bearish TJL2 → the relevant **preceding structural low**.
- Bullish QML → the relevant **preceding structural high associated with its
  formation**; Bearish QML → the relevant **preceding structural low associated
  with its formation**.

Rules: do **not** simply select the closest opposing TJL1; do not use future
pivots unavailable at formation; preserve the associated TJL1 identity through
extension and merging; never silently substitute another target. If association
is **ambiguous**, the opportunity is **non-executable** pending clarification.
If multiple predecessor candidates exist, preserve their identities and document
the selection rationale — never invent an undocumented priority.

**Amendment U11 (owner, 14 Dec 2026) — TJL2 target = next beyond-zone TJL1:**
for TJL2 opportunities the associated TJL1 is instead the **next confirmed
structural swing beyond the zone in the trade direction** (SELL: nearest swing
low strictly below the original zone lower boundary; BUY: nearest swing high
strictly above the original zone upper boundary), confirmed before entry.
The U4 predecessor can sit on the wrong side of entry (e.g. 3715.85 above a
3710.72 SELL entry) and reject valid setups; the next beyond-zone level always
lies in the trade direction from the zone. QML keeps predecessor association.

---

## 7. TJL2 — Structural Reversal Zones

TJL2 is one of the central components of BONZO L2: it is where the strategy
proposes that reversals may occur, defined entirely by H1 structure.

### 7.1 What TJL2 represents

A TJL2 is a **price zone constructed from a specific H1 candle**: a Higher Low
candle for bullish zones, a Lower High candle for bearish zones. The zone
captures the *body-to-extreme span of the very candle that formed the structural
turning point*. It represents the territory price defended (or attacked) at the
moment structure turned.

### 7.2 Formation candidates

- **Bullish TJL2 candidate:** forms at a **Higher Low** — a confirmed swing low
  that sits above the previous swing low (within bullish structure).
- **Bearish TJL2 candidate:** forms at a **Lower High** — a confirmed swing high
  that sits below the previous swing high (within bearish structure).

Identifying the candidate candle is only step one. A candidate is not yet a
usable zone (§7.4).

### 7.3 Zone geometry (owner-approved)

The zone is the vertical span between the candle's body edge and its extreme
wick:

```
Bullish TJL2 (at an HL candle)          Bearish TJL2 (at an LH candle)

        body top  ─────────                  wick high ═══════════
        ┌────────┐  ▲                            ▲
        │  body  │  │                        ┌────────┐
        └────────┘  │                        │  body  │  │
   zone │░░░░░░░░░░│ │ ← zone                 └────────┘  │ ← zone
        │░░░░░░░░░░│ │   (bottom of body      zone top ─────────┘   (top of body
        wick low ═══╧═══    to wick low)       wick high to top of body)
```

- **Bullish HL zone:** extends **from the bottom of the candle body to the wick
  low**.
- **Bearish LH zone:** extends **from the top of the candle body to the wick
  high**.

Rationale (conceptual): the body edge marks where the candle's decisive
buying/selling session closed the argument; the wick extreme marks the furthest
probe. The zone between them is the territory the turning candle actually
contested. Using only part of this span (e.g. body only, or wick tip only)
would misrepresent the structure the candle created.

### 7.4 D02 — Activation (owner-approved)

**A TJL2 becomes active only after its subsequent HH/LL structural confirmation.**

- Bullish: after the Higher Low candidate, price must go on to make a
  subsequent **Higher High**. Only then is the bullish TJL2 **active**.
- Bearish: after the Lower High candidate, price must go on to make a
  subsequent **Lower Low**. Only then is the bearish TJL2 **active**.

**Why potential zone ≠ valid zone.** A Higher Low *candidate* might still fail:
the next move down could break it, turning it into a mere pause in a decline.
The subsequent HH proves the HL actually held and structure resumed bullishly —
the low was a genuine defensive success, not a lull. Likewise the subsequent LL
proves the LH genuinely capped price. **Activation is the market certifying the
zone; formation is only the market proposing it.** Trading a pre-activation
candidate is trading an uncertified structure — a non-negotiable error (§17).

**Timing (owner-approved):** TJL2 becomes available at the **H1 confirmation
candle close** (`created_ts + 1 hour`). Interaction before that moment does not
count, even if price moves through the zone's price range earlier (§13).

### 7.5 D03 — Extension (owner-approved)

Some TJL2 structures are **extended** when price sweeps beyond the zone's outer
boundary and comes back:

- **Extension amount: 1.5× the original zone width**, added beyond the relevant
  outer boundary.
- **Total extended width: 2.5× the original width.**
- **Sweep trigger:** price **crosses the relevant boundary with its wick** and
  **closes back on the defended side**.

```
Bullish TJL2 extension (conceptual sketch)

   body-bottom edge ─────────────  ┐
   ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  │ original zone (width W)
   wick low ═════════════════════  ┘
        ↓ wick sweeps below…
   ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~   extension (width 1.5W)
   extended bottom ═══════════════

Bearish mirror: extension of 1.5W above the wick high, total 2.5W.
```

**Sweep logic (conceptual):** the wick beyond the boundary probes whether
defenders still lose control when the extreme is taken out; closing back on the
defended side shows the probe failed. That failed probe is precisely the
evidence that qualifies the area for extension treatment. A wick through the
boundary that *closes* beyond it is not a qualifying sweep — it is a breach,
assessed under invalidation (§7.7).

**Extension locality & limits (owner-adopted U8-B/U8-C, 14 Dec 2026):**
extension detection is chronological and live — **never retroactively inferred**
from historical candles before zone availability; a **completed H1 candle** is
required to certify extension; the sweep must occur **during actual interaction
with that particular available zone** (a crossing before availability cannot
extend it); each zone receives **at most one** D03 extension — no repeated or
compounding extensions, and a zone can never be extended a second time.
Original and extended boundaries are preserved independently.

### 7.5a Sweep lifecycle & sweep-based stop-loss (owner update U9, 14 Dec 2026)

A **sweep** is a strict wick crossing beyond the **original** outer boundary
(boundary touch is not a sweep) on completed H1 candles, after availability,
during interaction with that zone. Deterministic lifecycle:

- **SWEEPING:** sequence in progress. The extreme (lowest low / highest high)
  is tracked across **all** candles of the sequence (wick alone can set it).
  While sweeping, invalidation is judged against the **permitted 2.5× boundary**
  (original ∓ 1.5W) — this is what allows multi-candle sequences to exist.
- **RETURNED:** a completed H1 candle closes back on the defended side. This
  certifies the single D03 extension, expands the effective boundary, and
  **freezes the extreme immutably** (it never changes retrospectively).
- **EXCESSIVE:** any wick beyond the permitted 2.5× boundary. The setup is
  invalid forever — never clamped to the boundary, never executable via a later
  confirmation. Recorded explicitly.

**Stop-loss consequence (U9):** for a RETURNED sweep setup,
`SL = sweep_low − B` (bullish) or `sweep_high + B` (bearish), with the U3 buffer
`B = max(2×spread, 0.10×ATR(14,H1))` (§14). A swept setup with a missing extreme
is non-executable — there is **no silent fallback** to the zone-boundary stop.
Unswept setups retain the U3 effective-boundary stop (interpretation recorded in
§18 R5 for owner ratification).

**Sequencing:** a sweep alone is not an entry, and confirmations closing
**before** the sweep-return H1 close do not qualify for that setup (never
retroactively accepted). Confirmation must close at/after the return.

### 7.6 The strictly extended-confirmation restriction

**For extended TJL2 zones, only M5 engulfing confirmation is accepted. M1
MSS/CHoCH alone is insufficient.** (§9, §11.) This is a deliberate escalation:
an extended zone has already been swept once, so the evidence bar rises. The
restriction applies to extended TJL2 zones; it must not be generalized to other
opportunity families without evidence.

### 7.7 Zone lifecycle

```
Candidate ──(subsequent HH/LL)──► Active ──► interaction / possible extension ──► invalidation or played out
   │                                  │
   └── fails before activation ──► dead candidate (never tradable)
```

1. **Formation (candidate):** HL/LH candle creates the zone span (§7.3).
2. **Structural confirmation pending:** zone exists on the chart but is not yet
   tradable.
3. **Activation (D02):** subsequent HH (bullish) or LL (bearish) confirms;
   availability begins at that H1 confirmation candle close (§7.4).
4. **Eligible interaction:** price must enter **strictly inside** the zone —
   boundary-only touching is insufficient (§13).
5. **Possible extension (D03):** qualifying sweep → extended zone, 1.5W added,
   total 2.5W (§7.5), with the stricter confirmation rule (§7.6).
6. **Invalidation (owner-adopted U8-A, 14 Dec 2026):** judged on **completed
   H1 candle closes** against the **effective** boundary (including any valid
   D03 extension) — a bullish zone is invalidated when an H1 candle closes
   **below** its effective lower boundary; a bearish zone when an H1 candle
   closes **above** its effective upper boundary. **Wick penetration alone
   does not invalidate.** Invalidated zones **cannot reactivate**; a new
   structural formation creates a new zone identity. The structural stop logic
   (§14) applies on the same effective-boundary basis.

### 7.8 Merged zones

Zone merging is **conservative (owner-adopted U6, 14 Dec 2026)**. A merge is
permitted only when **all** hold: same family; same directional bias; price
intervals overlap by a positive amount; lifecycle states compatible; component
identities/source records preservable. Never merge TJL2 with QML, bullish with
bearish, boundary-touching-only zones, or incompatible lifecycle states. For a
valid merge: lower boundary = minimum component lower; upper = maximum
component upper; all component IDs and original geometries preserved; merged
availability begins at the **latest** component activation; each component's
TJL1 association preserved — if predecessor associations disagree or cannot be
reconciled, **no executable merged opportunity** is created.

---

## 8. QML — Quasimodo Structural Reversal Levels

QML is a **distinct** BONZO L2 reversal structure associated with an H1 trend
shift. It is not a variant of TJL2 and must never be collapsed into it.

### 8.1 The owner-approved anchor decision (mandatory)

The anchor selection below is an **owner-approved decision** and overrides any
generic textbook Quasimodo definition:

- **Bearish QML: the anchor is the earlier swing high** shown in the owner's
  approved strategy diagram.
- **Bullish QML: the anchor is the earlier swing low** shown in the owner's
  approved strategy diagram.

Generic Quasimodo descriptions that anchor differently must not be substituted.
If a proposed QML identification uses any other anchor, it is not a BONZO L2
QML.

> The owner's diagrams were not present in the workspace when U1–U8 were
> adopted into documentation and **have not been inspected** for that adoption.
> The anchor decision above is binding, and the formation lifecycle adopted in
> U5 (§8.3) now governs certification timing. Geometric details that exist only
> in the diagrams must not be fabricated; when the diagrams are available and
> inspected, they govern those details.

### 8.2 Additional approved QML rules

- **QML must remain distinct from TJL2.** Similar location does not merge the
  identities. There is no approved priority of one family over the other (§13).
- **QML is associated with a subsequent MSS or CHoCH trend shift.** The QML
  level belongs to a structure that the market subsequently shifts away from;
  that shift is part of its identity.
- **QML zone construction uses only the relevant wick.** Unlike TJL2 (body edge
  to wick extreme), the QML zone is built from the relevant wick only. Do not
  import TJL2 geometry into QML.
- **Its structural identity must be preserved** through analysis: a QML remains
  a QML (with its anchor and its associated shift) even when it overlaps other
  structures.

### 8.3 Formation & lifecycle (owner-adopted U5, 14 Dec 2026)

1. Identify the diagram-defined anchor (earlier swing high for bearish QML;
   earlier swing low for bullish QML).
2. Track the subsequent structural sequence.
3. Wait for the qualifying opposing **H1 MSS or CHoCH** (U1/U2 definitions, §9).
4. Certify the QML **only after** that qualifying completed H1 candle.
5. Availability begins at the confirmation candle close.
6. Preserve anchor identity, zone geometry (relevant wick only), formation
   event, and associated TJL1 (U4 predecessor).
7. Apply the U8-A invalidation rule (completed H1 close beyond the effective
   boundary; §7.7).

Do not invent additional intermediate swing requirements and do not substitute
generic QML definitions for the owner's diagram. **Limitation:** the diagrams
were not in the workspace and have not been inspected for this adoption, so
diagram-only geometric details beyond the anchor rule, wick-only construction,
and lifecycle above remain governed by the diagrams and must not be fabricated
(§18). A schematic illustration appears in §20; illustrations are teaching
aids, not rules.

### 8.4 Bullish and bearish QML

- **Bullish QML:** anchored to the **earlier swing low**; proposes a long-side
  reversal after the associated bearish-to-bullish shift context. Invalidation
  is judged on completed H1 closes beyond the effective lower boundary (U8-A);
  structural SL reference is below that boundary plus the U3 buffer (§14);
  objective is the associated TJL1 predecessor above (§6.5, §15).
- **Bearish QML:** anchored to the **earlier swing high**; proposes a short-side
  reversal after the associated bullish-to-bearish shift context. Mirror
  invalidation/SL/target logic above the structure.

### 8.5 QML relationships

- **With market structure:** QML is an H1 swing-structure phenomenon; its anchor
  is a confirmed H1 swing.
- **With MSS/CHoCH:** a subsequent MSS or CHoCH trend shift is associated with
  the QML — the shift is evidence the anchored structure has been superseded.
  MSS and CHoCH keep their separate identities here as everywhere (§9).
- **With TJL1:** QML reversal targets are TJL1 structural objectives (§6, §15).
- **With TJL2:** distinct family, no priority, chronology decides competition
  (§13).

---

## 9. MSS and CHoCH

MSS and CHoCH are BONZO L2's two **distinct, separately qualifying** structural
confirmation types. They are recognized in H1 structure analysis, are associated
with QML trend shifts, and — on M1 — serve as structural confirmation (§10).

### 9.1 The distinction (conceptual)

At the conceptual level the two ideas differ in *depth of evidence*:

- **CHoCH — Change of Character:** the first structural sign that the prevailing
  character is changing — the swing sequence produces its first opposite
  evidence (e.g. in a bullish HH/HL market, the first swing low breaking below
  the last Higher Low). "Character" language fits: the market's behaviour has
  changed its nature at the first test.
- **MSS — Market Structure Shift:** a structural shift in the market — the
  transition is established as the new governing structure rather than a single
  contradictory print. *(Operational test governs: under U1 (§9.3), a single
  completed candle closing beyond the opposing pivot with ≥50% body
  displacement can itself qualify as an MSS.)*

Both are **accepted as separate qualifying confirmation types** in BONZO L2. A
bonafide MSS qualifies; a bonafide CHoCH qualifies; they are not ranks on a
single ladder unless the owner defines them so.

### 9.2 Non-negotiable handling

- **Never merge MSS and CHoCH into one interchangeable label.** When reasoning,
  always state *which* one occurred. "Some shift happened" is not an acceptable
  analysis.
- **Never assume one is "stronger" and plan around that assumption** unless an
  approved definition says so.
- In opportunity arbitration and confirmation checks, MSS and CHoCH **retain
  their separate confirmation identities** (§13).

### 9.3 Adopted operational definitions (U1/U2, effective 14 Dec 2026)

**U1 — MSS.** A completed candle closes beyond the **latest confirmed opposing
structural pivot** in the direction of the shift, **with directional
displacement**:
- *Bullish MSS:* completed candle closes above the latest confirmed opposing
  swing high / lower high; break-candle real body ≥ **50% of its total
  high–low range**.
- *Bearish MSS:* completed candle closes below the latest confirmed opposing
  swing low / higher low; same ≥50% body requirement.

Wick-only penetration never qualifies. Confirmed pivots only (H1 1L/1R; M1
2L/2R). Completed candles only. Record timeframe, broken pivot identity,
break-candle identity, direction, timestamp.

**U2 — CHoCH.** A completed candle closes beyond the **protected structural
swing that maintained the previously established trend**:
- *Bullish CHoCH:* prior context bearish; close above the protected lower high.
- *Bearish CHoCH:* prior context bullish; close below the protected higher low.

Wick-only penetration never qualifies; completed-candle close is mandatory;
**displacement is not mandatory** for CHoCH. The protected swing must be
identifiable from the prior structure — otherwise record an **unclassified
structural break**, never a certified CHoCH. MSS and CHoCH apply independently
on H1 and on M1 with their respective pivots. **If one event satisfies both
definitions, record both classifications against the same event** — neither
label replaces the other, and their separate identities are preserved.

*Worked contrast:* a bullish candle closing just above the protected lower
high with a small body (20% of range) in a bearish prior trend is a **CHoCH**
(close beyond protected swing) but **not** an MSS (displacement <50%). The same
close with a 70%-of-range body beyond the latest opposing pivot satisfies
**both** — record both. A wick above the pivot closing back below satisfies
**neither**.

### 9.4 Role in the strategy

- **H1:** MSS/CHoCH mark trend transitions — the context in which QML trend
  shifts occur and in which reversal proposals against the old character become
  meaningful.
- **M1:** MSS/CHoCH are the structural-confirmation currency (§10). Directional
  agreement matters: a bullish reversal proposal needs bullish M1 confirmation,
  and vice versa.

---

## 10. M1 Structural Confirmation

### 10.1 Approved pivot convention

**M1 pivots use 2-left / 2-right candles.** An M1 swing high/low requires two
candles on each side confirming the extreme. Compared with H1's 1/1, this makes
M1 swings slower to confirm but less jumpy — appropriate for a confirmation
timeframe, where false structure is costly.

### 10.2 What counts as M1 confirmation

M1 confirmation is structural: an **MSS or a CHoCH on M1**, in the direction
agreeing with the proposed reversal:

- **Bullish reversal proposal** (bullish TJL2 or bullish QML): M1 must produce a
  bullish MSS or bullish CHoCH — M1 structure shifting up.
- **Bearish reversal proposal:** M1 must produce a bearish MSS or bearish CHoCH.

The two types keep their separate identities (§9.2); either qualifies (for
non-extended opportunities). Their operational definitions are the adopted
U1/U2 rules (§9.3) applied with M1 2L/2R pivots on completed candles —
including the rule that unidentifiable protected swings are recorded as
unclassified breaks, not certified CHoCH.

### 10.3 Relationship with TJL2 and QML

M1 confirmation *validates a location*. The sequence is always:

1. H1 defines an active zone (TJL2 activated per D02, or a QML).
2. Price interacts strictly inside the zone (§13).
3. M1 structure shifts in the reversal direction → qualifying confirmation.

M1 confirmation never creates a zone, never reactivates a dead zone, and never
substitutes for H1 structure. It answers the single question: "at this location,
has lower-timeframe structure begun to turn?"

### 10.4 Why BONZO L2 requires confirmation at all

Because **arrival is not evidence**. Price enters zones in every trend, including
trends that continue straight through them. Without confirmation, the trader
would be betting that every approach to a former HL/LH reverses — a claim the
market falsifies constantly. Confirmation converts a *location hypothesis* into
an *observed structural response*. The cost — later entries, some reversals
missed entirely — is the price of not buying/selling into continuing moves. For
extended TJL2 zones the bar rises further (§7.6, §11.4).

---

## 11. M5 Engulfing Confirmation

### 11.1 Engulfing candles

- **Bullish engulfing:** a bullish candle whose body engulfs (fully covers) the
  body of the prior bearish candle.
- **Bearish engulfing:** a bearish candle whose body engulfs the body of the
  prior bullish candle.

The engulfing candle is a body-versus-body contest: the engulfing side has
overwhelmed the immediately preceding opposing candle, not merely ticked above
or below it.

### 11.2 The overlap requirement (owner-approved)

**Minimum 50% body overlap with the relevant TJL2 zone.**

The engulfing candle's body must overlap at least half of the TJL2 zone's span
(body-edge to wick-extreme, §7.3). This ties the confirmation to the *zone*, not
merely to the price level: the candle must be doing its engulfing work *inside
the territory the structure defined*, across a substantial portion of it.

### 11.3 Three different events — do not conflate them

| Event | What happened | BONZO L2 status |
| --- | --- | --- |
| **Price touches a zone** | A wick or price print reaches the boundary | Nothing. Boundary-only contact is insufficient even for interaction (§13) |
| **A candle enters a zone** | Price trades strictly inside the zone | Valid interaction — but still no confirmation |
| **An engulfing candle satisfies overlap** | Engulfing body overlaps ≥50% of the TJL2 zone | Qualifying M5 confirmation (direction must agree) |

Most false entries in this strategy family come from promoting row 1 or row 2 to
row 3. The agent must always classify which row a scenario actually reached.

### 11.4 Extended TJL2 restriction (owner-approved)

**For extended TJL2 zones, only M5 engulfing confirmation is accepted. M1
MSS/CHoCH alone is insufficient.**

Conceptual rationale: an extended zone has already been swept beyond its
original boundary once (§7.5). Its claim to represent defence is weaker and its
span is larger (2.5W), so the strategy demands the stronger, zone-anchored
evidence of an engulfing candle with the required overlap rather than M1
structure alone. An M1 shift at an extended zone is *awaiting confirmation*, not
confirmation.

The approved wording ties the 50%-overlap engulfing requirement to **TJL2**
zones. Whether an identical overlap threshold applies to QML zones is **not
specified in U1–U8 or earlier decisions — residual ambiguity R4** (§18). Do not
generalize silently.

### 11.5 Directional agreement

Confirmation must agree with the proposal: bullish engulfing for long-side
reversals, bearish engulfing for short-side reversals. A strong engulfing candle
in the *continuation* direction at a zone is evidence against the reversal, not
for it.

---

## 12. M5 AOI — Area of Interest

### 12.1 Purpose

AOI adds **context** about where M5 structural interest concentrates. It is an
additional structural component layered onto the H1-first methodology — never a
replacement for TJL2 or QML (§12.5).

### 12.2 Construction (conceptual)

- **Structural points:** M5 swing points identified with the approved
  **2-left / 2-right candle pivot convention**.
- **Clustering (DBSCAN):** a density-based clustering method groups points that
  lie close together in price (conceptually), while isolated points are treated
  as noise rather than areas. Where many structural points concentrate — repeated
  swing highs/lows clustering in a price neighbourhood — the cluster marks an
  **Area of Interest**: territory the M5 market kept returning to and reacting
  around.
- **Structural areas of interest:** the resulting clusters describe price regions
  of repeated structural interaction on M5.

### 12.3 Buy-side / sell-side contextual interpretation

- A concentration of M5 swing **highs** above current price describes buy-side
  interest territory: a region where advances repeatedly stalled — a plausible
  contest area if price rises into it, and a natural reference when judging how
  far a bullish reversal might travel before meeting reported interest.
- A concentration of M5 swing **lows** below current price describes sell-side
  interest territory: repeated rejection/support ground below.

Like TJL1 on H1, an AOI is *observed geography* — testimony about where price
chose to turn before — rather than a prediction invented from distance.

### 12.4 Relationship with TJL2 and QML

AOI **contextualizes** a TJL2/QML proposal: e.g. a bullish TJL2 interaction that
also sits in or near a dense M5 sell-side cluster is a richer area than an
isolated zone touch. But AOI:

- does not create reversal zones (that is TJL2/QML's job, on H1),
- does not confirm entries (that is M1/M5 confirmation's job),
- does not override H1 structure, activation, or arbitration rules.

### 12.5 Adopted initial configuration (U7, 14 Dec 2026)

| Parameter | Adopted value |
| --- | --- |
| Timeframe | M5 |
| Structural pivots | 2L/2R |
| Algorithm | DBSCAN |
| Distance metric | Pairwise square-root ATR-normalized distance |
| Epsilon | 0.50 |
| Minimum samples | 2 |

Rules: only information available at decision time may influence AOI
membership; underlying structural points are retained; noise points are
recorded, not silently discarded.

**Tradable-AOI amendment (U10, owner-directed 14 Dec 2026):** AOI clusters are
now also an executable family under tightened V2 parameters — minimum 4 points,
direction purity ≥75% (swing-low clusters → BUY proposals, swing-high clusters
→ SELL proposals; tied clusters never trade), strict-interior entry, and
**dual confirmation** (both an M1 MSS/CHoCH leg *and* an M5 engulfing leg with
≥50% zone-span overlap; neither alone qualifies). SL beyond the cluster's
distal edge ± U3 buffer; TP at the U4 predecessor. AOI never merges with TJL2.
Untightened AOI trading failed its validation gate badly (PF 0.85); V2 passed
(AOI subset PF 1.203, 40 trades, short-window sim) — still validation-pending
evidence, not a profitability claim. QML remains non-executable (R1).
**Location-direction correction:** direction is by location vs price (overhead
= SELL, underneath = BUY), not point kind. The location-V2 retest gave AOI
PF 2.636 on only 19 trades (below the ≥20 gate, profit concentrated in 2
trades), and widened-span variants (pad 0.25×/0.5×/1.0×ATR) all failed the
gate (PF 0.954/0.783/0.337) despite halving pass-throughs — dual confirmation
inside thin clusters is the bottleneck (79.6% of episodes exit with no leg).
**Owner override (14 Dec 2026):** AOI execution enabled with raw (unpadded)
location-V2 clusters despite the 19-trade gate miss (owner accepted the
thin-sample risk explicitly); detection/context continues for all clusters.

This is the **adopted initial configuration requiring historical validation** —
the parameters are not claimed proven optimal. One recorded ambiguity: the
adopted text names the metric but does not state the ATR lookback used for
normalization; no value is invented here (§18).

---

## 13. Opportunity Validity and Arbitration

This section defines when a potential reversal becomes an **eligible BONZO L2
opportunity**, and how competing opportunities are resolved.

### 13.1 The six approved decisions

1. **Strictly-inside interaction.** Price must enter **strictly inside** the zone.
   Boundary-only touching is insufficient — for interaction, for confirmation,
   and for any downstream eligibility.
2. **Activation timing.** TJL2 becomes available at the **H1 confirmation candle
   close** (`created_ts + 1 hour`). Before that moment the zone is not tradable,
   whatever price does.
3. **Merged zones respect activation timing.** Merging zones never accelerates
   availability; the merged entity is bound by its components' activation (§7.8).
4. **No family priority.** There is **no arbitrary QML-over-TJL2 priority** (and
   none in the other direction either). Family identity carries no ranking.
5. **Chronology-based arbitration.** Opportunity selection follows
   **deterministic chronology-based arbitration**: opportunities are resolved by
   their time order, deterministically — the earlier qualifying opportunity is
   the one that stands; later competing claims do not displace it by preference.
6. **Separate confirmation identities.** MSS and CHoCH remain distinct qualifying
   confirmation types (§9); arbitration and eligibility checks never blur them.

### 13.2 The five-stage vocabulary (never skip a stage)

| Stage | Definition | Needs |
| --- | --- | --- |
| **1. Potential reversal area** | Price territory that *might* host a reversal (candidate TJL2, QML structure) | H1 structure only |
| **2. Active structural zone** | The area has passed its activation requirement (TJL2: D02 subsequent HH/LL + availability time; QML: per its approved formation/association) | Structural confirmation on H1 |
| **3. Valid zone interaction** | Price entered **strictly inside** the active zone, after availability | Stage 2 + strictly-inside entry |
| **4. Qualifying confirmation** | M1 MSS/CHoCH **or** M5 engulfing (≥50% body overlap), direction-agreeing — M5 engulfing **only** if the zone is an extended TJL2 | Stage 3 + correct confirmation type |
| **5. Eligible trading opportunity** | Stages 1–4 satisfied, arbitration resolved, structural SL and TJL1 TP defined | All applicable stages |

Promoting a stage-1 area directly to stage 5 is the characteristic BONZO L2
error. Each stage must be *earned* in order, using only information available at
that time. **Using future market information to justify a past decision is a
non-negotiable violation (§17).**

### 13.3 Classification vocabulary for scenarios

- **Valid (eligible):** all applicable stages complete; arbitration resolved.
- **Invalid:** a required condition is contradicted (boundary-only touch treated
  as entry; wrong-direction confirmation; pre-activation trading; fixed-point
  SL/TP presented as methodology; merged identity errors; etc.).
- **Not yet active:** the zone exists as a candidate but activation (D02 /
  availability time / QML association) has not occurred.
- **Awaiting confirmation:** active zone, valid interaction occurred, but no
  qualifying confirmation yet (including: extended TJL2 with only M1
  confirmation so far).
- **Unresolved:** classification depends on an unspecified detail (§18), or
  mandatory information is missing. State what is known and what blocks the call.

### 13.4 Why coincidence is not eligibility

Conditions occurring "around the same price" do **not** combine into a valid
opportunity unless they relate to the **same opportunity chain**: the same zone,
the same direction, applicable timing, and the correct confirmation type for that
zone's state. An engulfing candle near a zone but not overlapping it, an M1 shift
in the right direction at the wrong time, or AOI density near an inactive zone
are neighbours, not components. Eligibility is a chain, not a collage.

### 13.5 Arbitration in practice

```mermaid
flowchart TD
    A["Two or more candidate opportunities<br/>claim relevance"] --> B["Discard any not yet at stage 4<br/>(active + interacted + confirmed)"]
    B --> C["No family priority:<br/>QML ≠ TJL2 ranking"]
    C --> D["Deterministic chronology:<br/>earliest qualifying opportunity stands"]
    D --> E["Losing/competing claims do not<br/>override the standing opportunity"]
```

Simultaneous events use this **deterministic ordering (owner-adopted U8-E)**:
(1) event timestamp; (2) candle close timestamp; (3) zone activation
timestamp; (4) structural formation timestamp; (5) stable zone ID as final
tie-breaker. If two opportunities are genuinely simultaneous and cannot be
distinguished even by this ordering, record them as **competing** rather than
inventing a winner. Arbitration additionally requires: separate zone identities
stay separate opportunities; reprocessing the same confirmation must not create
duplicate trades; competing same-direction opportunities select the **earliest
eligible**; complete event history is preserved; opposite-direction
opportunities from the same unresolved event must not both execute (U8-F).

---

## 14. Structural Stop-Loss

### 14.1 Philosophy

The stop-loss exists to declare the reversal idea **wrong at the point where its
structural premise breaks**. A BONZO L2 reversal asserts: "this structural area
should hold/defend." The stop therefore belongs **beyond the structural
invalidation level** — beyond the zone and the swing structure that created it —
not at a fixed distance chosen for convenience.

### 14.2 Per family (adopted U3 geometry; effective boundaries)

| Family | Direction | Invalidation idea |
| --- | --- | --- |
| Bullish TJL2 | Long proposal at an HL zone | **Below the effective lower boundary**, minus buffer |
| Bearish TJL2 | Short proposal at an LH zone | **Above the effective upper boundary**, plus buffer |
| Bullish QML | Long proposal at anchored swing-low structure | **Below the effective bullish QML zone's lower boundary**, minus buffer |
| Bearish QML | Short proposal at anchored swing-high structure | **Above the effective bearish QML zone's upper boundary**, plus buffer |

**Sweep-based SL precedence (owner update U9):** if the setup swept and returned
(§7.5a), the reference boundary is the **actual sweep extreme**, not the zone
boundary: bullish `SL = sweep_low − B`; bearish `SL = sweep_high + B`. The
extreme is frozen at return, the buffer is the same U3 `B`, and risk/volume/RR
are always recalculated from this final distance. Excessive or in-progress
sweeps, and returned sweeps with a missing extreme, are **non-executable**.

**Adopted buffer (owner-adopted U3, 14 Dec 2026):**
`B = max(2 × spread, 0.10 × ATR(14, H1))` — spread in price units, H1 ATR(14)
from completed H1 candles only — added **beyond the relevant distal effective
boundary** (table above). Final prices respect the instrument's valid price
increment. **Broker stop-distance restrictions must never silently move the SL
closer to the invalidation boundary: if a valid structural SL cannot be placed,
the trade is ineligible.** This buffer is an **owner-adopted initial parameter
requiring historical validation — not a proven profitability optimum.**

### 14.3 Structural buffers — purpose

A buffer beyond the raw structural extreme exists so that the stop triggers on
*genuine structural failure*, not on a trivial wick print beyond the extreme
that the structure itself would regard as noise. The buffer serves the
invalidation idea; it is not a licence to widen stops arbitrarily. Its adopted
size is the U3 formula above — a starting parameter for historical validation,
not an optimum claim.

### 14.4 Fixed-point stops are not the methodology

Fixed-point stop-loss calculations are **diagnostic-only**. An analysis that
says "stop is 30 points away" as its risk definition is not BONZO L2 methodology,
however useful such figures may be for after-the-fact diagnostics. **Never
present fixed-point SL as the approved approach (§17).**

---

## 15. Structural Take-Profit

### 15.1 TJL1 as the objective

Take-profit in BONZO L2 is taken at the **associated TJL1 structural level**
(§6): the historical H1 swing territory in the direction of the proposed
reversal.

- **Bullish TJL2 reversal →** target is the associated TJL1 above (prior swing-
  high territory the reversal is proposing to travel toward).
- **Bearish TJL2 reversal →** target is the associated TJL1 below.
- **QML reversals →** likewise target their associated TJL1 on the reversal side.

### 15.2 Why structural targets

Because TJL1 levels are where the market *demonstrated* turning behaviour, they
are the natural contests a reversal will meet. Targeting them respects observed
market geography: the trade proposes travel from one tested structure to the
next tested structure. Arbitrary distances know nothing about where those
contests lie.

### 15.3 Target association rule (owner-adopted U4, 14 Dec 2026)

The associated TJL1 is the **structural predecessor** in the chronological
sequence at opportunity formation (§6.5): preceding structural high for
bullish TJL2/QML, preceding structural low for bearish TJL2/QML (QML: the
predecessor associated with its formation). Never the closest opposing level
by default, never a future pivot, never a silent substitution. **Ambiguous
association ⇒ non-executable** pending clarification; multiple candidates keep
their identities with a documented rationale. Fixed-point take-profit figures
remain **diagnostic-only**, never the approved methodology (§14.4).

---

## 16. Complete Trading Methodology

### 16.1 The interconnected sequence

1. **Understand H1 market structure** — swing sequence, HH/HL/LH/LL character (§5).
2. **Identify structural highs and lows** — confirmed 1/1 pivots only (§5.1).
3. **Recognize TJL1 and TJL2** — target geography and HL/LH reversal-zone candidates (§6, §7).
4. **Recognize potential QML structures** — anchor-based, distinct from TJL2 (§8).
5. **Establish zone confirmation and activation** — D02 subsequent HH/LL for TJL2; availability at confirmation-candle close; merged zones bound by activation (§7.4, §13).
6. **Observe price interaction with eligible zones** — strictly inside, after availability (§13).
7. **Evaluate M1 structural confirmation** — MSS/CHoCH, 2/2 pivots, direction-agreeing (§10).
8. **Evaluate M5 engulfing confirmation** — engulfing body with ≥50% overlap of the TJL2 zone (§11).
9. **Apply stricter confirmation to extended TJL2 zones** — M5 engulfing only; M1 alone insufficient (§7.6).
10. **Consider M5 AOI context** — concentration context from 2/2 M5 structural points (§12).
11. **Resolve competing opportunities** — chronology-based arbitration; no family priority (§13).
12. **Establish structural invalidation** — stop beyond the structure (§14).
13. **Establish the associated TJL1 target** — structural objective (§15).

Only then is an opportunity **eligible** (§13.2, stage 5).

### 16.2 Mandatory, conditional, contextual

| Status | Elements |
| --- | --- |
| **Mandatory (every opportunity)** | H1 structure context; confirmed-swing basis; an active zone (TJL2 after D02/availability, or QML per approved rules); strictly-inside interaction after availability; qualifying directional confirmation of the correct type for the zone's state; structural invalidation concept; associated TJL1 objective concept |
| **Conditional** | Extended TJL2 → M5-engulfing-only confirmation; zone extension itself (only on qualifying sweep); merged-zone timing respect (when zones merge); arbitration (when ≥2 candidates compete) |
| **Contextual / supportive** | M5 AOI presence and side (supporting evidence and travel context — never a substitute for TJL2/QML, never standalone confirmation) |
| **Alternative families** | TJL2-based **or** QML-based opportunity; M1 MSS/CHoCH **or** M5 engulfing confirmation (except extended TJL2). Not every opportunity exhibits every component — distinct families exist precisely so that each path can qualify on its own terms |

```mermaid
flowchart TD
    S1["1 H1 structure + swings"] --> S2["2–4 TJL1 · TJL2 candidates · QML anchors"]
    S2 --> S3["5 Activation (D02 / availability)"]
    S3 --> S4["6 Strictly-inside interaction"]
    S4 --> S5["7–9 Confirmation<br/>M1 MSS/CHoCH · M5 engulfing · extended ⇒ M5 only"]
    S5 --> S10["10 AOI context (M5)"]
    S10 --> S11["11 Chronology arbitration"]
    S11 --> S12["12 Structural SL · 13 TJL1 TP"]
    S12 --> OK["Eligible BONZO L2 opportunity"]
```

---

## 17. Non-Negotiable Strategy Rules

The agent must **never**:

1. Treat BONZO L2 as a continuation (or breakout) strategy — it is reversal-only.
2. Replace the approved QML anchors (earlier swing high for bearish, earlier
   swing low for bullish) with generic Quasimodo definitions.
3. Confuse TJL1 (structural target levels) with TJL2 (structural reversal zones).
4. Treat a zone touch — especially a boundary-only touch — as a valid entry or
   valid interaction.
5. Activate TJL2 before its subsequent HH/LL structural confirmation (D02), or
   trade it before its availability moment (H1 confirmation candle close).
6. Use fixed-point SL/TP as the approved methodology (diagnostic-only).
7. Merge MSS and CHoCH into one interchangeable confirmation label.
8. Allow M1 confirmation alone for extended TJL2 entries — M5 engulfing only.
9. Apply arbitrary QML-over-TJL2 (or TJL2-over-QML) family priority.
10. Use future market information to justify a past decision.
11. Invent missing strategy parameters (buffers, clustering values, definitions,
    selection rules) and present them as owner-approved.
12. Present unapproved assumptions as owner-approved rules — and, conversely,
    demote owner-approved rules to mere suggestions.
13. (U1/U2) Certify an MSS without completed-close + ≥50% body displacement, or
    a CHoCH without a completed close beyond an identifiable protected swing —
    or force one label where an event satisfies both (record both).
14. (U3) Move a structural SL closer to invalidation because of broker
    stop-distance limits — the trade is ineligible instead. Never present the
    U3 buffer as a proven optimum.
15. (U4) Select the closest opposing TJL1 by default, use future pivots, or
    silently substitute targets. Ambiguous association = non-executable.
16. (U6/U8-D) Merge TJL2 with QML, merge opposite directions, merge
    boundary-touching-only zones, or merge incompatible lifecycle states.
17. (U8-A/B/C) Invalidate on wick penetration, reactivate an invalidated zone,
    retroactively infer extension, extend before availability/outside actual
    interaction, or extend any zone a second time.
18. (U8-E/F) Invent a simultaneity winner, create duplicate trades from one
    confirmation event, or execute opposite-direction opportunities arising
    from the same unresolved event.
19. (U9) Clamp an excessive sweep extreme to the permitted boundary, treat a
    boundary touch as a sweep, mutate a frozen sweep extreme, fall back to the
    zone-boundary stop for a swept setup with missing extreme data, or accept a
    confirmation that closed before the sweep return.
20. (U10) Trade an AOI cluster on a single confirmation leg, trade a tied/
    low-purity or <4-point AOI cluster, merge AOI with TJL2/QML, or treat AOI
    presence alone (without entry + dual confirmation) as an entry.

Equally binding positive duties: keep MSS and CHoCH identities separate; keep
QML distinct from TJL2 with its wick-only construction; require strictly-inside
interaction; respect activation timing for merged zones; resolve competition by
deterministic chronology.

---

## 18. Adopted Resolutions U1–U10 and Residual Ambiguities

**Effective 14 December 2026, the owner adopted resolutions U1–U8.** Full
definitions, rationale, and eligibility consequences live in the authoritative
register `docs/OWNER_STRATEGY_DECISIONS.md` and are applied throughout this
skill (§5–§16). Summary of what changed:

- **U1 MSS** — completed close beyond latest confirmed opposing pivot **with**
  ≥50%-of-range body displacement (§9.3).
- **U2 CHoCH** — completed close beyond the identifiable protected swing; no
  displacement requirement; unidentifiable ⇒ unclassified break; dual
  classification recorded when both U1 and U2 are satisfied (§9.3).
- **U3 SL buffer** — beyond effective distal boundary by
  `max(2 × spread, 0.10 × ATR(14, H1))`; broker-distance infeasibility ⇒
  ineligible; initial parameter requiring historical validation (§14).
- **U4 TJL1 association** — structural predecessor at formation; ambiguous ⇒
  non-executable (§6.5).
- **U5 QML lifecycle** — anchor → sequence → qualifying H1 MSS/CHoCH →
  certification at that completed candle → availability at its close (§8.3).
- **U6 Merging** — same family/direction, positive overlap, compatible
  lifecycle; latest activation governs; irreconcilable TJL1 ⇒ not executable
  (§7.8).
- **U7 AOI** — DBSCAN, epsilon 0.50, min samples 2, pairwise square-root
  ATR-normalized distance, M5 2L/2R points; contextual only (§12.5).
- **U8** — invalidation on completed H1 close beyond effective boundary
  (never wick; never reactivates); live single D03 extension only during
  interaction with an available zone; TJL2/QML overlap independence;
  deterministic tie-breaking order; earliest-eligible arbitration;
  mixed/uncertain context honesty (§7.5, §7.7, §13.5).

### Residual ambiguities (explicitly not invented)

- **R1 — Owner QML diagrams not inspected.** No diagram files were present in
  the workspace for the U1–U8 adoption. Diagram-only geometric details beyond
  the anchor rule, wick-only construction, and U5 lifecycle remain governed by
  the diagrams; do not fabricate them (§8.3).
- **R2 — AOI normalization ATR lookback unspecified.** U7 names the metric but
  not its ATR lookback. Owner clarification required; no value assumed (§12.5).
- **R3 — Pivot tie handling.** Equal highs/lows under 1L/1R and 2L/2R remain
  unspecified by U1–U8 and earlier decisions. Owner clarification required.
- **R4 — M5 engulfing overlap applicability to QML.** The ≥50% rule is
  established for TJL2 zones; no QML overlap threshold is stated. Owner
  clarification required before asserting one (§11.4).
- **R5 — Sweep-SL scope (U9 interpretation).** Adopted reading: sweep-based SL
  applies to swept-and-returned setups; unswept setups retain the U3
  zone-boundary SL. During an active sweep, U8-A invalidation is judged against
  the permitted 2.5× boundary. If a sweep is intended mandatory for every entry,
  owner confirmation is required (§7.5a, §14).

For each residual item the agent's correct behaviour is unchanged: **state what
is established, name the gap, explain the consequence, decline to invent.**

---

## 19. Common Misinterpretations

| Misinterpretation | Correction |
| --- | --- |
| "Price touched the zone, so we can enter." | Touch ≠ strictly-inside interaction ≠ confirmation. Three different events (§11.3, §13). |
| "MSS and CHoCH are the same thing with two names." | Distinct qualifying types with separate identities (§9). Always name which one occurred. |
| "The HL candle makes the TJL2 tradable." | Formation ≠ activation. D02 subsequent HH/LL + availability time required (§7.4). |
| "QML is just a TJL2 with a fancier name." | Distinct family: different anchor rule, wick-only zone, associated shift, preserved identity (§8). |
| "Use the textbook Quasimodo anchor." | Owner-approved anchors only: earlier swing high (bearish) / earlier swing low (bullish) (§8.1). |
| "TJL1 is the entry zone; TJL2 is where we take profit." | Reversed. TJL1 = target levels; TJL2 = reversal zones (§6). |
| "M1 confirmation works anywhere, including extended zones." | Extended TJL2 accepts **M5 engulfing only** (§7.6). |
| "When QML and TJL2 overlap, prefer QML." | No family priority exists. Deterministic chronology arbitrates (§13). |
| "A 30-point stop/target is close enough to structural." | Fixed-point SL/TP is diagnostic-only, never the methodology (§14.4, §15.3). |
| "AOI density confirms the entry." | AOI is context. Confirmation is M1 MSS/CHoCH or M5 engulfing (§12.4). |
| "Several good-looking things near the same price = a valid setup." | Eligibility is a chain on the same zone/direction/timing, not a collage (§13.4). |
| "The second candle later proves the swing was there all along, so it was confirmed." | Recognition timing governs decisions; no future information in past calls (§5.1, §17.10). |
| "An engulfing candle anywhere near the zone counts." | Direction must agree **and** (for TJL2) ≥50% body overlap with the zone is required (§11). |
| "Extension is just a bigger zone, same rules." | Extension changes the confirmation rule: M5 engulfing only (§7.5–7.6). |
| "Any close beyond a pivot is an MSS." | MSS additionally needs ≥50%-of-range body displacement (U1); without it, at most an unclassified break / possible CHoCH (§9.3). |
| "A close beyond the protected swing is automatically CHoCH." | Only if prior trend + protected swing are identifiable; otherwise record unclassified (U2). If both U1+U2 fit, record both. |
| "Pick the closest TJL1 as target." | Predecessor association governs (U4); ambiguous ⇒ non-executable (§6.5). |
| "Broker stops are too tight, so nudge the SL inside." | Never move SL closer; the trade is ineligible (U3, §14). |
| "Wick below the zone invalidates it." | Invalidation needs a completed H1 **close** beyond the effective boundary (U8-A); wicks alone do not invalidate (they may sweep/extend). |
| "Zone got extended once; a second sweep extends it again." | At most one extension per zone; no re-extension/compounding (U8-B/C). |
| "Merge the overlapping TJL2 and QML into one super-zone." | Cross-family merging is prohibited; keep identities independent (U6/U8-D). |
| "AOI parameters are still unknown / AOI can confirm entries." | Initial U7 configuration is adopted (validation required); AOI stays contextual, never a mandatory filter or generator (§12.5). |
| "Sweep extreme exceeded the 2.5× boundary; clamp SL to the boundary." | Excessive sweeps are invalid setups forever — never clamped, never executable (U9, §7.5a). |
| "Confirmation arrived during the sweep; it should count once price returns." | Confirmations closing before the sweep-return H1 close never qualify for that setup (U9 sequencing). |
| "Swept setup but extreme data lost — just use the zone boundary." | Missing extreme on a RETURNED setup = non-executable; no silent fallback (U9, §14). |

---

## 20. Educational Examples

> **All examples below are simple hypothetical illustrations invented for
> teaching.** Prices and sequences are fictional; they demonstrate how to *reason*
> with BONZO L2 concepts. They are not historical trades, imply no profitability,
> and — where a rule detail is unresolved — are labelled as conceptual sketches,
> not rules.

### E1. Bullish H1 structure

Confirmed swings: low 100 → high 112 → low 104 → high 118 → low 108 → high 126…
Each high exceeds the last (HH), each low sits above the last (HL): bullish
character. Pullbacks never undercut the prior swing low. *Lesson: structure is a
sequence property; no single candle creates it.*

### E2. Bearish H1 structure

Confirmed swings: high 200 → low 188 → high 196 → low 182 → high 190 → low 174…
LH + LL throughout: bearish character. Rallies keep failing below the prior
swing high. *Mirror of E1 with opposite character.*

### E3. Bullish TJL2

In E1's bullish structure, the HL at **108** was formed by a candle whose body
bottom is 110 and wick low is 108. Bullish TJL2 zone = **[108, 110]** (bottom of
body to wick low, §7.3). *Lesson: the zone is read off the HL candle itself —
body edge to extreme.*

### E4. Bearish TJL2

In E2's bearish structure, an LH at **196** was formed by a candle whose body
top is 193 and wick high is 196. Bearish TJL2 zone = **[193, 196]** (top of body
to wick high). *Mirror geometry.*

### E5. TJL2 activation (D02)

E3's bullish zone is only a candidate while price oscillates near 108–112. When
price then makes a new confirmed swing high **above 118 (HH)**, the bullish
TJL2 becomes **active**; availability begins at that H1 confirmation candle's
close. Before the HH, any dip into [108, 110] was *not yet active* — even if
price had visited it. *Lesson: the subsequent HH certifies the HL held.*

### E6. TJL2 extension and sweep (D03)

Later, price falls back toward the activated bullish zone [108, 110] (width W=2).
A wick probes to **105** — crossing the zone's outer (bottom) boundary — and the
candle **closes back above 110**, on the defended side. Qualifying sweep →
extension of 1.5W = 3 units below the zone: extended span **[105, 110]**, total
width 5 = 2.5W. *Lesson: wick-through + close-back qualifies; close-through
would be a breach, not a sweep.*

### E7. Bullish QML (schematic — anchor rule only)

Price has been falling through a bearish sequence. The **earlier swing low**
(anchor, per owner's approved decision) sits at 88; price later rallies and
falls again toward that anchored territory, and a subsequent bullish shift
(MSS or CHoCH — named separately, §9) is associated with the structure. The QML
zone uses **only the relevant wick** around the anchor structure. *This sketch
teaches anchor + shift association + wick-only construction under the adopted
U5 lifecycle (certify only after the qualifying completed H1 MSS/CHoCH;
availability at its close). Diagram-only geometric details remain governed by
the owner's diagrams, which were not in the workspace (§18 R1).*

### E8. Bearish QML (schematic — mirror)

Rising market stalls at the **earlier swing high** anchor (say 240); price later
returns toward it and a bearish MSS/CHoCH shift follows. Wick-only zone at the
anchor; short-side reversal proposal targeting TJL1 below. *Mirror of E7.*

### E9. MSS vs CHoCH under the adopted U1/U2 definitions

Bearish prior trend (LH/LL), protected swing = last lower high at 110;
latest opposing pivot for MSS purposes = that same confirmed LH at 110.
- Candle A closes at 110.4 with body 110.1→110.4 inside a 110.0–111.0 range
  (body = 30% of range): **CHoCH yes** (completed close above protected LH, no
  displacement needed), **MSS no** (body <50%).
- Candle B closes at 112 with body 110.5→112 inside a 110.2–112.4 range
  (body ≈68% of range): **both CHoCH and MSS** — record both classifications.
- Candle C wicks to 113 but closes at 109: **neither** (wick-only penetration).
*Lesson: name each classification the event earns; never force one label.*

### E16. Structural SL with the U3 buffer (illustrative numbers)

Bullish TJL2 effective zone [3683.53, 3688.52]. SL reference = below 3683.53,
minus buffer `B = max(2×spread, 0.10×ATR14H1)`. Illustrative only: spread
0.20 → 0.40; ATR(14,H1) 8.00 → 0.80; B = 0.80; SL ≈ 3682.73 (rounded to the
instrument increment). If broker stop-distance forbade that placement, the
trade would be **ineligible** — the SL must never be nudged closer. *The buffer
is an adopted initial parameter requiring historical validation.*

### E17. Merging — valid and invalid

Two bullish TJL2 zones [100,104] and [103,107], both activated, compatible
lifecycle: positive overlap (103–104) → valid merge [100,107], availability at
the later activation, component TJL1 associations preserved. Same spans but
one TJL2 + one QML, or zones merely touching at 104/104: **no merge** (U6).
If the components' TJL1 predecessors cannot be reconciled: merged zone exists
structurally but is **not executable** (U4).

### E19. Sweep-based SL (U9 worked example)

Bullish zone [98,100], permitted low 95. H1 sequence: (1) low 97.0, close 97.5 —
sweep starts, extreme 97.0; (2) low 96.2, close 97.0 — extreme updates to 96.2;
(3) low 96.8, close 99.0 — **return**: extension certified, extreme frozen at
96.2. An M1 bullish MSS closing *before* candle (3)'s close would be rejected;
one closing after it qualifies. With buffer B=0.8, SL = 96.2 − 0.8 = **95.4**,
and risk/volume are recalculated from that distance. Had any candle wicked
below 95.0, the setup would be excessive/invalid forever — never clamped.

### E18. Invalidation vs sweep (U8-A vs D03)

Bullish zone effective [105,110] (after one valid extension). An H1 candle
wicks to 103 but closes at 108: sweep/extension territory — **not invalidated**
(wick alone). A later completed H1 candle closes at 104.5 (**below 105**):
**invalidated**, permanently; a subsequent rally creates no reactivation — only
a new structural formation with a new identity can be considered.

### E10. M1 confirmation at a bullish TJL2

Price enters strictly inside the active bullish TJL2 [108, 110]. On M1 (2/2
pivots), swings shift from LH/LL to HH/HL — a bullish MSS (or CHoCH, named as
such) forms after the interaction. Direction agrees with the long-side proposal
at a non-extended zone → qualifying confirmation. *Lesson: location proposed,
M1 structure disposed.*

### E11. M5 engulfing confirmation with overlap

Same bullish zone [108, 110]. A bearish candle spanning 109.8 → 110.6 (body) is
followed by a bullish engulfing candle, body **109.6 → 111.4**, which covers the
prior body and overlaps the zone [108, 110] across 0.4+ units — more than 50%
of the 2-unit zone? No: overlap = 110 − 109.6 = 0.4 = 20% → **fails** the 50%
rule. A stronger engulfing body 108.8 → 111.4 overlaps [108,110] by 1.2 = 60%
→ **passes**. *Lesson: engulfing shape alone is not enough; the zone-overlap
arithmetic decides.*

### E12. Extended TJL2 awaiting confirmation

E6's extended bullish zone [105, 110] is interacted with strictly inside. M1
prints a bullish CHoCH. Classification: **awaiting confirmation** — for extended
zones M1 alone is insufficient; only an M5 engulfing (with required overlap)
qualifies (§7.6). *Lesson: the same evidence qualifies at a normal zone and does
not qualify at an extended one.*

### E13. Structural stop-loss reasoning

Bullish TJL2 [108, 110] long proposal. The idea asserts the HL structure holds;
feeling stopped *inside* [108, 110] by ordinary zone noise would misdeclare the
idea dead. Structural SL therefore sits **below the effective lower boundary
(3683-style: below the zone low), minus the U3 buffer**
`B = max(2 × spread, 0.10 × ATR(14, H1))` (§14.2, E16). A "15-point stop" would
be a diagnostic figure, not BONZO methodology.

### E14. Structural take-profit reasoning

The same long proposal targets the **associated TJL1 above** — the prior
confirmed swing-high territory (e.g. the 118/126 region of E1) rather than a
+"40 points" objective. If price reaches that structural territory, the reversal
has travelled structure-to-structure. *Which* TJL1 is "associated" follows the
owner's selection rule (U4) — do not invent it.

### E15. Arbitration

A bullish QML (later) and a bullish TJL2 (earlier) both receive interaction and
confirmation in overlapping fashion. There is no QML-over-TJL2 preference:
**deterministic chronology** decides — the earlier qualifying opportunity stands
(§13.1.5). Family prestige never arbitrates.

```mermaid
flowchart LR
    A["H1 structure<br/>(HH/HL or LH/LL)"] --> B["TJL2 candidate<br/>at HL / LH candle"]
    B --> C["D02 activation<br/>next HH / LL"]
    C --> D["Strictly-inside<br/>interaction"]
    D --> E{"Sweep + close back?"}
    E -->|"Yes"| F["Extended zone 2.5W<br/>M5 engulfing ONLY"]
    E -->|"No"| G["Normal zone<br/>M1 MSS/CHoCH or M5 engulfing"]
    F --> H["Confirm direction-agreeing"]
    G --> H
    H --> I["Chronology arbitration"]
    I --> J["Structural SL + TJL1 TP"]
```

---

## 21. Knowledge Validation

Answer each question from BONZO L2 rules (not generic trading lore). Classifications
use §13.3 vocabulary. Explanations name the decisive rule.

**Q1. Why is BONZO L2 reversal-only rather than breakout/continuation?**
*Answer:* It bets that meaningful H1 structural areas — former HL/LH defences and
QML anchors — are where exhaustion and rejection occur; entries there carry
naturally defined invalidation (beyond the defining structure) and objective
(TJL1), instead of paying up for trend persistence. Continuation entries would
abandon the favourable-location and defined-invalidation edges (§3).

**Q2. What is structurally confirmed, and when, on H1?**
*Answer:* Swings, under the 1-left/1-right pivot convention; a swing exists only
once its right-hand candle confirms it. Unconfirmed extremes are not swings and
cannot found zones/targets (§5.1).

**Q3. Define HH, HL, LH, LL in one line each.**
*Answer:* HH — swing high above prior swing high; HL — swing low above prior
swing low; LH — swing high below prior swing high; LL — swing low below prior
swing low (§5.2).

**Q4. Bullish vs bearish structure?**
*Answer:* Bullish = HH+HL sequence; bearish = LH+LL sequence. Character is a
sequence property, not a single break (§5.3).

**Q5. What is TJL1, and what is it not?**
*Answer:* TJL1 is a structural target level from historical confirmed swing
highs/lows — the profit-objective geography. It is not an entry zone, not an
arbitrary distance, and not TJL2 (§6).

**Q6. State TJL2 zone geometry for bullish and bearish.**
*Answer:* Bullish (HL candle): bottom of body → wick low. Bearish (LH candle):
top of body → wick high (§7.3).

**Q7. *Scenario:* A bullish HL candle has formed; price dips into its span
before making any new high. Tradable?**
*Answer:* **Not yet active.** D02 requires the subsequent HH; availability
begins at the H1 confirmation candle close (§7.4). Formation ≠ activation.

**Q8. *Scenario:* Subsequent HH confirmed and availability time passed; price
wick touches exactly the zone's boundary and retreats. Interaction?**
*Answer:* **Invalid as interaction.** Strictly-inside entry is required;
boundary-only touching is insufficient (§13.1.1).

**Q9. Extension arithmetic: original width W. Extended width? Sweep trigger?**
*Answer:* Extension adds 1.5W beyond the relevant boundary; total = 2.5W.
Trigger: wick crosses the boundary and price closes back on the defended side
(§7.5, D03).

**Q10. *Scenario:* Wick sweeps below a bullish zone but the candle closes below
the zone. Extended?**
*Answer:* **No.** Close-through is a breach, not a qualifying sweep; extension
requires close-back on the defended side (§7.5).

**Q11. Complete the anchor rule: Bearish QML anchor? Bullish QML anchor?**
*Answer:* Bearish → earlier swing high (owner's diagram). Bullish → earlier
swing low. Generic definitions must not be substituted (§8.1).

**Q12. Three ways QML differs from TJL2?**
*Answer:* (1) Anchor-based identity from earlier swing high/low, not HL/LH
candle span; (2) wick-only zone construction vs TJL2 body-edge-to-wick span;
(3) associated with subsequent MSS/CHoCH trend shift; identity preserved
distinctly (§8.2).

**Q13. How must MSS and CHoCH be handled in analysis?**
*Answer:* As separate qualifying confirmation types with separate identities —
name which occurred; never merge into one label (§9.2, §13.1.6).

**Q14. State BONZO's operational MSS definition (U1).**
*Answer:* A completed candle closes beyond the latest confirmed opposing
pivot with displacement — break-candle body ≥50% of its total high–low range
(bullish: close above latest confirmed swing high/LH; bearish: close below
latest confirmed swing low/HL). Wick-only never qualifies; confirmed pivots
only (H1 1L/1R, M1 2L/2R); record pivot + candle + direction + timestamp (§9.3).

**Q15. M1 pivot convention and confirmation currency?**
*Answer:* 2-left/2-right pivots; confirmation = M1 MSS or CHoCH, direction-
agreeing with the proposal (§10).

**Q16. Why require lower-timeframe confirmation at all?**
*Answer:* Arrival at a zone is not evidence of reversal; trends routinely pass
through zones. Confirmation converts a location hypothesis into an observed
structural response (§10.4).

**Q17. State the M5 engulfing overlap rule.**
*Answer:* Engulfing body must overlap **at least 50% of the relevant TJL2 zone**,
with direction agreeing (§11.2, §11.5).

**Q18. Distinguish touch / enter / qualifying engulfing.**
*Answer:* Touch = boundary contact (insufficient); enter = strictly inside
(valid interaction, no confirmation yet); qualifying engulfing = engulfing body
satisfying the ≥50% zone-overlap rule in the agreeing direction (§11.3).

**Q19. *Scenario:* Extended TJL2 interacted with; M1 bullish CHoCH forms; no M5
engulfing yet. Classification?**
*Answer:* **Awaiting confirmation.** Extended zones accept M5 engulfing only;
M1 alone is insufficient (§7.6, §11.4).

**Q20. *Scenario:* Normal (non-extended) TJL2; M5 engulfing overlaps 30% of the
zone; direction agrees. Confirmed?**
*Answer:* **No — awaiting confirmation.** 30% < the 50% minimum (§11.2).
Shape without overlap arithmetic does not qualify.

**Q21. What is AOI, and what is it not?**
*Answer:* AOI = M5 areas derived by DBSCAN-clustering 2/2-pivot structural
points; concentrations mark structural interest (buy-/sell-side context). It is
not a zone family, not confirmation, and not a TJL2/QML replacement (§12).

**Q22. What is the adopted AOI configuration (U7)?**
*Answer:* M5, 2L/2R pivots, DBSCAN, pairwise square-root ATR-normalized
distance, epsilon 0.50, minimum samples 2 — an **initial configuration
requiring historical validation**, not a proven optimum. Decision-time
information only; retain points, record noise; AOI stays contextual, never a
mandatory filter. Residual gap: the normalization ATR lookback is unspecified
(§12.5, §18 R2).

**Q23. List the five eligibility stages.**
*Answer:* (1) Potential reversal area → (2) Active zone → (3) Valid
(strictly-inside) interaction → (4) Qualifying confirmation → (5) Eligible
opportunity after arbitration, with structural SL/TP defined (§13.2).

**Q24. TJL2 availability timing?**
*Answer:* At the H1 confirmation candle close, `created_ts + 1 hour` (§13.1.2).

**Q25. *Scenario:* Price enters a TJL2's span two hours before its availability
moment. Valid interaction?**
*Answer:* **Invalid for eligibility.** Interaction must occur after availability;
merged zones likewise respect activation timing (§13.1.2–3).

**Q26. QML and TJL2 opportunities both qualify; QML formed later. Which stands?**
*Answer:* The earlier qualifying opportunity under deterministic chronology.
No QML-over-TJL2 priority exists (§13.1.4–5).

**Q27. Where does a bullish TJL2 stop belong (U3)?**
*Answer:* Below the **effective** zone's lower boundary, minus buffer
`B = max(2 × spread, 0.10 × ATR(14, H1))` (completed H1 candles; respect price
increment). If broker stop-distance forbids valid placement, the trade is
**ineligible** — never move the SL closer. Buffer = adopted initial parameter
requiring validation; fixed-point stops remain diagnostic-only (§14).

**Q28. *Scenario:* Trader sets TP "exactly 50 points above entry" and calls it
BONZO TP. Verdict?**
*Answer:* **Invalid as BONZO methodology.** TP must be the associated TJL1
structural objective; fixed-point figures are diagnostic-only (§15).

**Q29. *Scenario:* Bearish TJL2 active; price strictly inside; bearish M5
engulfing with 65% zone overlap; TJL1 below identified; no competitor. Class?**
*Answer:* **Valid (eligible)** — stages 1–5 complete, correct confirmation type
and overlap, direction agreeing, arbitration trivially resolved (§13.2).

**Q30. *Scenario:* M1 MSS appears near an inactive QML area with no H1 shift
association. Eligible?**
*Answer:* **Invalid / not yet active.** Neighbouring evidence is not a chain;
QML requires its approved formation/association, and confirmation never creates
a zone (§13.4, §10.3).

**Q31. *Scenario:* Two confirmations land in the same candle for competing
opportunities. Arbitration result?**
*Answer:* Apply the U8-E deterministic order: event timestamp → candle close
timestamp → zone activation timestamp → formation timestamp → stable zone ID.
Earliest eligible wins for same-direction competition; no duplicates from one
event; opposite-direction claims from the same unresolved event never both
execute. Genuinely indistinguishable ⇒ record as competing, invent no winner
(§13.5).

**Q32. Summarize the complete BONZO L2 chain in one breath.**
*Answer:* H1 structure → confirmed swings → TJL1/TJL2/QML identification →
activation → strictly-inside interaction → M1/M5 confirmation (M5-only if
extended) → AOI context → chronology arbitration → structural SL + TJL1 TP
(§16.1).

**Q33. *Scenario:* A candle closes above the protected LH in a bearish trend,
body only 25% of range. MSS, CHoCH, both, or neither?**
*Answer:* **CHoCH only.** Completed close beyond the protected swing certifies
CHoCH (U2, no displacement needed); MSS fails the ≥50% body rule (U1). If body
had been ≥50% beyond the latest opposing pivot, record **both** (§9.3).

**Q34. *Scenario:* Closest opposing swing is 5 away; the structural predecessor
identified at formation is 15 away. Which TJL1 is the target?**
*Answer:* The **predecessor** (U4). Closest-by-default selection is prohibited,
future pivots are forbidden, identity is preserved through extension/merging,
and ambiguity makes the opportunity non-executable (§6.5).

**Q35. *Scenario:* Two bullish TJL2 zones overlap by a positive amount and are
both available; a bullish QML overlaps the same area. What merges?**
*Answer:* Only the two **TJL2** zones may merge (same family/direction,
positive overlap, compatible lifecycle; availability = latest activation;
min/max boundaries; associations preserved). The QML **never** merges with
TJL2 — record both interactions if price enters the overlap and evaluate each
family under its own rules (U6, U8-D).

**Q36. *Scenario:* A bullish zone is wicked below twice, closes back inside
both times; later an H1 candle closes below the effective lower boundary.
Status and further extensions?**
*Answer:* The first qualifying live sweep (during interaction, completed H1)
extends it **once**; the second sweep cannot re-extend (U8-B/C). The later
completed-H1 close below the effective boundary **invalidates** it permanently
— no reactivation; only a new formation/new identity may be considered
(U8-A) (§7.5, §7.7).

**Q37. *Scenario:* Bullish zone [98,100] (W=2, permitted low 95). H1 candles:
low 97 close 97.5; low 96.2 close 97.0; low 96.8 close 99.0 (return). M1 bullish
MSS closes after the third candle. SL basis and price (buffer 0.8)?**
*Answer:* Sweep sequence extreme = **96.2** (multi-candle, frozen at return).
Post-return confirmation qualifies chronologically. SL = 96.2 − 0.8 = **95.4**
(sweep-extreme basis, U9) — not the 98 boundary, not the 95 permitted boundary
(§7.5a, §14).

**Q38. *Scenario:* Same zone; a candle wicks to 94.8 (beyond permitted 95) and
closes back at 99. Later a perfect bullish CHoCH forms. Executable?**
*Answer:* **No.** Excessive sweep (>2.5× permitted) = invalid setup forever:
recorded, never clamped to 95, never executable via later confirmation (U9).

**Q39. *Scenario:* M1 bullish MSS closes while the H1 sweep is still in
progress (no return candle yet). Price later returns. Does the earlier MSS
confirm the setup?**
*Answer:* **No.** Confirmations closing before the sweep-return H1 close are
rejected for that setup and never retroactively accepted; a fresh qualifying
confirmation at/after the return close is required (§7.5a).

**Q40. *Scenario:* Price enters a 3-point AOI cluster; M1 CHoCH and a strong M5
engulfing both print. Tradable?**
*Answer:* **No.** U10 V2 requires ≥4 points (and ≥75% purity, dual legs). A
3-point cluster is below the adopted minimum regardless of confirmation
strength (§12.5). With ≥4 pure points, *both* legs are additionally required —
either leg alone never qualifies an AOI trade.

---

## 22. Glossary

- **AOI (Area of Interest):** M5 price region from DBSCAN clustering of
  2L/2R-pivot M5 structural points; concentrations of structural interest.
  Adopted initial config (U7): epsilon 0.50, min samples 2, pairwise
  square-root ATR-normalized distance; validation required. Since U10, qualifying
  clusters (≥4 points, ≥75% pure kind, dual M1+M5 confirmation) are also tradable;
  direction is by location (overhead cluster = SELL resistance, underlying =
  BUY support — a BUY AOI can never sit above price).
  All other AOI remains contextual.
- **CHoCH (Change of Character):** Distinct qualifying confirmation type (U2):
  completed-candle close beyond the identifiable protected swing of the prior
  trend; no displacement requirement; unidentifiable protected swing ⇒
  unclassified break. Never merged with MSS; dual-recorded when both fit.
- **DBSCAN:** Density-based clustering used for AOI: groups nearby structural
  points, treats isolated points as noise (recorded, retained). Adopted initial
  parameters in U7 (§12.5); normalization ATR lookback unspecified (R2).
- **D02 (Activation):** Owner-approved rule that a TJL2 is active only after its
  subsequent HH/LL confirmation; availability at the H1 confirmation candle close.
- **D03 (Extension):** Owner-approved extension rule: +1.5× zone width, total
  2.5×, on a wick-cross + close-back sweep.
- **Eligible opportunity:** Stage-5 state (§13.2): active zone, valid interaction,
  qualifying confirmation, arbitration resolved, structural SL/TP defined.
- **Engulfing (M5 confirmation):** Body engulfing the prior opposing body;
  qualifying at a TJL2 only with ≥50% body overlap with the zone and agreeing
  direction (QML overlap applicability open — §18 R4).
- **Extended TJL2:** TJL2 after a qualifying sweep extension (total width 2.5W);
  accepts M5 engulfing confirmation only.
- **HH / HL / LH / LL:** Higher High / Higher Low / Lower High / Lower Low —
  relations between successive confirmed swings (§5.2).
- **MSS (Market Structure Shift):** Distinct qualifying confirmation type (U1):
  completed-candle close beyond the latest confirmed opposing pivot with body
  ≥50% of the break candle's high–low range. Never merged with CHoCH;
  dual-recorded when both U1 and U2 are satisfied.
- **Pivot (1/1, 2/2):** Candle-count confirmation convention for swings:
  H1 = 1-left/1-right; M1 and M5 AOI points = 2-left/2-right.
- **QML (Quasimodo Structural Reversal Level):** Distinct H1 reversal structure;
  anchored to earlier swing high (bearish) / earlier swing low (bullish) per
  owner's diagram; wick-only zone; certified only after qualifying H1
  MSS/CHoCH, available at that candle's close (U5 lifecycle, §8.3);
  diagram-only geometry governed by the owner's diagrams (§18 R1).
- **Structural invalidation:** The point/structure whose breach falsifies the
  reversal idea; basis of the stop-loss (§14).
- **Structural target / TJL1:** Historical H1 swing-based level used as the
  take-profit objective; associated by structural predecessor at formation
  (U4) — never closest-by-default; ambiguous association ⇒ non-executable.
- **Predecessor association:** The TJL1 identity fixed by the chronological
  structural sequence at opportunity formation (U4); preserved through
  extension and merging.
- **Effective boundary:** A zone's operative boundary including its single
  valid D03 extension (U8); basis for invalidation (U8-A) and SL reference (U3).
- **Protected swing:** The swing that maintained the prior trend; its
  completed-close break defines CHoCH (U2). While intact, the established
  trend stands (U8-G).
- **Mixed/uncertain context:** H1 state when confirmed evidence conflicts and
  no reliable trend exists (U8-G); zones still follow individual lifecycles.
- **Sweep:** Strict wick crossing beyond the original zone boundary (completed
  H1 candles) that stays within the permitted 2.5× boundary; close-back on the
  defended side = return, certifying the single D03 extension. Boundary touch
  is not a sweep. Wick beyond the permitted boundary = excessive/invalid (U9).
- **Sweep extreme:** Lowest low (bullish) / highest high (bearish) across the
  whole qualifying sweep sequence, frozen immutably at return; basis of the
  sweep-based SL (U9, §14). **Return:** the completed H1 close back on the
  defended side that completes the sweep sequence.
- **TJL1:** Structural target levels from historical swing highs/lows (§6).
- **TJL2:** Structural reversal zones at HL (bullish) / LH (bearish) candles,
  spanning body edge to wick extreme; activated per D02 (§7).

---

**Final principle:** Teach — and reason with — BONZO L2 as a *trading strategy*:
structure first, location second, confirmation third, invalidation and objective
always structural, and humility about every detail the owner has not yet
finalized.
