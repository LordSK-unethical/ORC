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

> **Documentation note:** At the time this skill was created, the workspace
> contained no owner strategy documents and no owner diagrams. Everything marked
> owner-approved below comes from the owner's approved decision list supplied for
> this skill. Details normally found in diagrams or detailed specifications —
> exact MSS/CHoCH operational definitions, QML formation sequence beyond the
> anchor decision, stop-loss buffer geometry, target-selection geometry, detailed
> zone-merging rules, and AOI clustering parameters — are therefore recorded as
> **unresolved** (see §18), not invented. If owner documents or diagrams later
> become available, the agent must inspect them and update its understanding from
> them, taking precedence over generic textbook definitions.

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
  specified in the approved decisions available to this skill — unresolved**
  (§18). The agent must not invent a tie rule.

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
sequence does. (Exactly how mixed/internal sequences — e.g. HH followed by LL
without an intervening qualifying break — are classified is not specified in the
approved decisions available here; see §18.)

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
**CHoCH** (§9) and for the trend shifts associated with QML (§8). BONZO L2's
exact operational definitions of MSS and CHoCH — which break type, measured
between which swings, confirmed how — are **not finalized in the material
available to this skill and remain unresolved** (§18). The agent must reason
about transitions at this conceptual level and flag the operational gap, rather
than presenting a textbook definition as the BONZO rule.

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

### 6.5 What is *not* established

- When several candidate historical swings exist, **which** TJL1 is selected
  for a given TJL2/QML opportunity is **unresolved** — no target-selection rule
  is invented here (§18).
- Any minimum-distance or proximity rule between entry zone and TJL1 is likewise
  **unresolved**.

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

Whether an extended zone may be re-extended by a further sweep, and how
extensions interact with expiry, is **not specified in the approved decisions
available here — unresolved** (§18).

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
6. **Invalidation:** when the structure the zone represents is overrun, the zone
   is dead as a reversal proposal and the structural stop logic applies (§14).
   The exact invalidation trigger (wick-close vs candle-close beyond which
   boundary) is **not specified in the approved decisions available here —
   unresolved** (§18). The agent must not invent it.

### 7.8 Merged zones

Adjacent or overlapping TJL2 zones may be treated as merged in analysis, but
**merged zones must respect activation timing** (§13): a merged entity cannot
become available before the activation of its components permits. The detailed
merging geometry (which zones merge, how the merged span is drawn, survival on
conflict) is **unresolved** (§18) — do not invent it.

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

> The owner's diagrams were not present in the workspace when this skill was
> created. The anchor decision above is therefore carried as the binding rule,
> and the full formation sequence that the diagrams illustrate (§8.3) is marked
> unresolved where it goes beyond the approved decisions. If the diagrams become
> available, inspect them and read the formation sequence from them.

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

### 8.3 Formation — what is established, what is not

Established: an earlier swing high (bearish) or swing low (bullish) serves as
anchor; the structure is associated with a subsequent MSS/CHoCH trend shift; the
zone uses only the relevant wick.

**The complete step-by-step formation sequence** — the exact order of swings, the
precise point at which a QML is deemed formed versus confirmed, and its full
lifecycle — **is unresolved in the material available here** (§18). The agent
must describe QML formation at the level of the approved decisions and flag the
gap, using the owner's diagrams as the authority when they are available. A
schematic illustration appears in §20; illustrations are teaching aids, not
rules.

### 8.4 Bullish and bearish QML

- **Bullish QML:** anchored to the **earlier swing low**; proposes a long-side
  reversal after the associated bearish-to-bullish shift context. Invalidation
  sits beyond the QML structure (exact geometry unresolved, §14/§18); objective
  is the associated TJL1 above (§15).
- **Bearish QML:** anchored to the **earlier swing high**; proposes a short-side
  reversal after the associated bullish-to-bearish shift context. Invalidation
  beyond the QML structure; objective is the associated TJL1 below.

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
  contradictory print.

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

### 9.3 What is unresolved

The **exact operational definitions** — which swings are compared, what break
qualifies, what confirmation (candle close, subsequent swing, pivot rules) each
requires, on H1 and on M1, and whether the two differ by break depth, swing
count, or confirmation delay — are **unresolved in the material available here**
(§18). The owner must supply them; the agent must not invent them and must not
present generic textbook MSS/CHoCH definitions as BONZO L2 rules.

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
non-extended opportunities). Exact operational swing-break definitions for M1
MSS/CHoCH are **unresolved** (§9.3/§18).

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
specified in the approved decisions available here — unresolved** (§18). Do not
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

### 12.5 Parameters — unresolved

The exact clustering configuration — distance/epsilon parameter, minimum-points
parameter, the metric and any price/time scaling used, which structural points
are included, how a cluster becomes a drawn AOI span, and AOI lifecycle/expiry —
is **unresolved in the material available here** (§18). The agent must not invent
parameter values. AOI is therefore used in this skill qualitatively: *presence
and side of concentration*, never precise cluster arithmetic.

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

Exact simultaneity handling (two confirmations in the same candle/time instant)
is **not specified in the approved decisions available here — unresolved**
(§18). The agent must flag a genuine simultaneity tie as unresolved rather than
inventing a tiebreak, while still applying the approved chronology principle to
all non-simultaneous cases.

---

## 14. Structural Stop-Loss

### 14.1 Philosophy

The stop-loss exists to declare the reversal idea **wrong at the point where its
structural premise breaks**. A BONZO L2 reversal asserts: "this structural area
should hold/defend." The stop therefore belongs **beyond the structural
invalidation level** — beyond the zone and the swing structure that created it —
not at a fixed distance chosen for convenience.

### 14.2 Per family (conceptual placement; exact geometry unresolved)

| Family | Direction | Invalidation idea |
| --- | --- | --- |
| Bullish TJL2 | Long proposal at an HL zone | Invalidated below the zone — below the HL wick low / originating swing low, plus buffer |
| Bearish TJL2 | Short proposal at an LH zone | Invalidated above the zone — above the LH wick high / originating swing high, plus buffer |
| Bullish QML | Long proposal at anchored swing-low structure | Invalidated beyond the QML structure on the downside, beyond the anchor-side extreme as defined by the approved formation |
| Bearish QML | Short proposal at anchored swing-high structure | Invalidated beyond the QML structure on the upside |

**The exact buffer value and exact reference geometry (which extreme, measured
how, buffer sized how) must come from approved documentation. In the material
available here they are UNRESOLVED (§18).** The agent must never state a buffer
number, a pip allowance, or a multiplier as a BONZO L2 rule.

### 14.3 Structural buffers — purpose

A buffer beyond the raw structural extreme exists so that the stop triggers on
*genuine structural failure*, not on a trivial wick print beyond the extreme
that the structure itself would regard as noise. The buffer serves the
invalidation idea; it is not a licence to widen stops arbitrarily. Its size and
geometry are precisely the unresolved items in §18.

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

### 15.3 What is unresolved

- **Exact target-selection geometry:** which candidate TJL1 is "the associated"
  one when several historical swings exist, and any distance/proximity
  qualifications — **unresolved** (§18). Do not invent a selection rule.
- Fixed-point take-profit figures are **diagnostic-only**, never the approved
  methodology (§14.4).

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

Equally binding positive duties: keep MSS and CHoCH identities separate; keep
QML distinct from TJL2 with its wick-only construction; require strictly-inside
interaction; respect activation timing for merged zones; resolve competition by
deterministic chronology.

---

## 18. Unresolved Specifications

The following details genuinely remain unresolved after reviewing the available
documentation (the owner's approved decision list). No owner diagrams or detailed
specifications were present in the workspace at creation time; items depending on
them are recorded here rather than invented. **The agent must treat each item
below as open until the owner clarifies it.**

### U1. Exact MSS operational definition
- **Established:** MSS is a distinct qualifying confirmation type; it denotes a
  market structure shift; it is recognized on H1 (trend transitions, QML
  association) and M1 (confirmation); direction must agree with the proposal.
- **Unknown:** which swings are compared; what break qualifies; what candle/swing
  confirmation is required; how it differs operationally from CHoCH.
- **Why it matters:** without it, MSS-vs-CHoCH classification of borderline
  shifts — and therefore some confirmation calls — cannot be made definitively.
- **Owner clarification needed:** approved MSS definition (H1 and M1 if different).

### U2. Exact CHoCH operational definition
- **Established:** mirror of U1 for Change of Character; distinct qualifying type.
- **Unknown:** same class of details as U1.
- **Why it matters / clarification needed:** as U1.

### U3. Exact structural stop-loss buffer and geometry
- **Established:** SL is structural invalidation beyond the zone/structure;
  fixed-point stops are diagnostic-only.
- **Unknown:** buffer value/sizing basis; exact reference extreme per family
  (zone edge vs originating swing vs anchor extreme); wick-vs-close trigger.
- **Why it matters:** stop placement is where the idea's falsification lives;
  guessing it changes every trade's risk definition.
- **Owner clarification needed:** buffer rule + per-family reference geometry.

### U4. Exact target-selection (TJL1) geometry
- **Established:** TP is the associated TJL1 structural objective; fixed-point
  targets are diagnostic-only.
- **Unknown:** selection among multiple candidate historical swing levels;
  any distance/proximity qualification; partial-target conventions if any.
- **Why it matters:** different TJL1 choices change expected travel and quality
  judgement materially.
- **Owner clarification needed:** TJL1 association/selection rule per family.

### U5. Complete QML lifecycle and formation sequence
- **Established:** anchor = earlier swing high (bearish) / earlier swing low
  (bullish) per owner's diagram; distinct from TJL2; associated with subsequent
  MSS/CHoCH shift; zone uses only the relevant wick; identity preserved.
- **Unknown:** full swing-by-swing formation sequence; formed-vs-confirmed
  moment; zone span endpoints beyond "relevant wick"; lifecycle/expiry.
- **Why it matters:** QML identification is anchor-plus-sequence; without the
  sequence the agent can verify anchors but cannot certify formations.
- **Owner clarification needed:** the approved diagrams + formation lifecycle.

### U6. Detailed zone-merging rules
- **Established:** merged zones must respect activation timing.
- **Unknown:** which zones merge and when; merged span construction; behaviour
  on partial activation; conflict resolution inside a merged zone.
- **Why it matters:** merging changes zone geometry and availability; invented
  merging produces invented zones.
- **Owner clarification needed:** merging criteria and geometry.

### U7. Exact AOI clustering configuration
- **Established:** AOI comes from clustering M5 structural points (2/2 pivots)
  via DBSCAN; AOI is contextual, never a TJL2/QML replacement.
- **Unknown:** epsilon/distance parameter, minimum-points parameter, metric and
  scaling, included point types, cluster-to-AOI span construction, lifecycle.
- **Why it matters:** parameter choices change which areas count as "of interest."
- **Owner clarification needed:** full clustering configuration.

### U8. Secondary open details (derived)
- Equal high/low (tie) handling under each pivot convention (§5.1).
- Classification of mixed/internal swing sequences (§5.3).
- TJL2 invalidation trigger precise form — wick-close vs candle-close beyond
  which boundary (§7.7).
- Re-extension of an already-extended TJL2 (§7.5).
- Whether the 50% engulfing-overlap requirement applies to QML zones (§11.4).
- Simultaneous-confirmation arbitration tiebreak (§13.5).
- Mandatory-vs-contextual status of AOI per opportunity family (§16.2 presents
  AOI as contextual; owner confirmation needed).

For each item the agent's correct behaviour is identical: **state the established
part, name the gap, explain the consequence, and decline to invent the missing
rule.**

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
teaches anchor + shift association + wick-only construction; the full formation
sequence is unresolved (U5) and must be read from the owner's diagrams.*

### E8. Bearish QML (schematic — mirror)

Rising market stalls at the **earlier swing high** anchor (say 240); price later
returns toward it and a bearish MSS/CHoCH shift follows. Wick-only zone at the
anchor; short-side reversal proposal targeting TJL1 below. *Mirror of E7.*

### E9. MSS vs CHoCH (conceptual sketch)

Bullish HH/HL market; price then prints a confirmed swing low **below the last
HL**. That first break of character is the CHoCH-type event (first opposite
evidence). If the sequence then establishes the new governing structure, the
shift is an MSS-type event. *Conceptual only: which one a given break counts as
is governed by the owner's exact definitions (U1/U2) — always name the type you
are claiming and flag the definition gap.*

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
idea dead. Structural SL therefore sits **beyond the zone's downside invalidation
( below the HL wick low), plus the structural buffer** — whose exact value/
geometry is unresolved (U3). A "15-point stop" would be a diagnostic figure, not
BONZO methodology.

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

**Q14. Can the agent state BONZO's exact operational MSS definition today?**
*Answer:* **Unresolved (U1).** Conceptual distinction only; exact swing-break/
confirmation definition awaits owner clarification. Inventing one is prohibited
(§18).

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

**Q22. Are AOI clustering parameters known?**
*Answer:* **Unresolved (U7).** Epsilon, minimum points, metric/scaling, point
inclusion, span construction and lifecycle all await owner clarification; none
may be invented (§12.5).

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

**Q27. Where does a bullish TJL2 stop belong, conceptually?**
*Answer:* Beyond structural invalidation — below the zone/HL wick low — plus the
structural buffer. Exact buffer/geometry: **unresolved (U3)**; fixed-point stops
are diagnostic-only (§14).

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
*Answer:* **Unresolved (U8)** for the simultaneity tiebreak specifically — flag
it honestly; the approved principle (deterministic chronology, no family
priority) governs all non-simultaneous cases (§13.5).

**Q32. Summarize the complete BONZO L2 chain in one breath.**
*Answer:* H1 structure → confirmed swings → TJL1/TJL2/QML identification →
activation → strictly-inside interaction → M1/M5 confirmation (M5-only if
extended) → AOI context → chronology arbitration → structural SL + TJL1 TP
(§16.1).

---

## 22. Glossary

- **AOI (Area of Interest):** M5 price region derived from DBSCAN clustering of
  2/2-pivot M5 structural points; concentrations of structural interest. Context
  only; parameters unresolved (U7).
- **CHoCH (Change of Character):** Distinct qualifying structural-confirmation
  type denoting change of prevailing character; exact operational definition
  unresolved (U2). Never merged with MSS.
- **DBSCAN:** Density-based clustering concept used for AOI: groups nearby
  structural points, treats isolated points as noise. BONZO parameters unresolved.
- **D02 (Activation):** Owner-approved rule that a TJL2 is active only after its
  subsequent HH/LL confirmation; availability at the H1 confirmation candle close.
- **D03 (Extension):** Owner-approved extension rule: +1.5× zone width, total
  2.5×, on a wick-cross + close-back sweep.
- **Eligible opportunity:** Stage-5 state (§13.2): active zone, valid interaction,
  qualifying confirmation, arbitration resolved, structural SL/TP defined.
- **Engulfing (M5 confirmation):** Body engulfing the prior opposing body;
  qualifying at a TJL2 only with ≥50% body overlap with the zone and agreeing
  direction (QML overlap applicability unresolved, U8).
- **Extended TJL2:** TJL2 after a qualifying sweep extension (total width 2.5W);
  accepts M5 engulfing confirmation only.
- **HH / HL / LH / LL:** Higher High / Higher Low / Lower High / Lower Low —
  relations between successive confirmed swings (§5.2).
- **MSS (Market Structure Shift):** Distinct qualifying confirmation type denoting
  a structural shift; exact operational definition unresolved (U1). Never merged
  with CHoCH.
- **Pivot (1/1, 2/2):** Candle-count confirmation convention for swings:
  H1 = 1-left/1-right; M1 and M5 AOI points = 2-left/2-right.
- **QML (Quasimodo Structural Reversal Level):** Distinct H1 reversal structure;
  anchored to earlier swing high (bearish) / earlier swing low (bullish) per
  owner's diagram; wick-only zone; associated with subsequent MSS/CHoCH shift;
  full lifecycle unresolved (U5).
- **Structural invalidation:** The point/structure whose breach falsifies the
  reversal idea; basis of the stop-loss (§14).
- **Structural target / TJL1:** Historical H1 swing-based level used as the
  take-profit objective; selection geometry unresolved (U4).
- **Sweep:** Wick crossing the relevant zone boundary with a close back on the
  defended side; qualifies TJL2 extension (D03).
- **TJL1:** Structural target levels from historical swing highs/lows (§6).
- **TJL2:** Structural reversal zones at HL (bullish) / LH (bearish) candles,
  spanning body edge to wick extreme; activated per D02 (§7).

---

**Final principle:** Teach — and reason with — BONZO L2 as a *trading strategy*:
structure first, location second, confirmation third, invalidation and objective
always structural, and humility about every detail the owner has not yet
finalized.
