# Units

Five synthetic observations adapted from Jishu Sengupta’s discussion series. These cases isolate questions for review. Their expected behavior is a proposal unless it is verified against the current pilot scorer.

## 1/5 · Shared instruction

**Synthetic source** — All dimensions in this section are in mm.

**Case to review** — The section-level unit applies to each otherwise unmarked box.

## 2/5 · Currency header

**Synthetic source** — Claimed amount (NZD) appears over cells marked $.

**Case to review** — The column header supports NZD even when individual boxes show only a symbol.

## 3/5 · Ambiguous symbol

**Synthetic source** — Requested amount ($) has no currency code or jurisdiction cue.

**Case to review** — Keep currency unresolved in the absence of supporting evidence.

## 4/5 · Contextual currency

**Synthetic source** — All payments are in CAD appears in footer instructions.

**Case to review** — A page-level statement supports interpreting $ as CAD.

## 5/5 · Mixed units

**Synthetic source** — Record mass in kg, height in cm, and BMI without a printed unit.

**Case to review** — A converter must preserve quantities and avoid inventing a unit for BMI.

Use the [FormSpec change process](../../CONTRIBUTE.MD#proposing-a-formspec-change) to compare these observations with the current pilot and to record evidence before proposing a contract or scoring change.
