# Text renderings

Five synthetic observations adapted from Jishu Sengupta’s discussion series. These cases isolate questions for review. Their expected behavior is a proposal unless it is verified against the current pilot scorer.

## 1/5 · Combined address

**Synthetic source** — Supply recipient name and full mailing address in one box.

**Case to review** — Line breaks and punctuation may vary while preserving address components.

## 2/5 · Controlled wording

**Synthetic source** — Write country of citizenship in full.

**Case to review** — A country code and a printed name require a form-aware equivalence policy.

## 3/5 · Printed name order

**Synthetic source** — Emergency contact (family name first).

**Case to review** — Two strings can name the same person while only one follows the required rendering.

## 4/5 · Table address

**Synthetic source** — Enter each volunteer’s current address in their own row.

**Case to review** — Whitespace normalization cannot repair an address assigned to the wrong person.

## 5/5 · Japanese address

**Synthetic source** — 氏名 and 連絡先住所 appear in separate boxes.

**Case to review** — Review script variants and address equivalence with a fluent reviewer before scoring.

Use the [FormSpec change process](../../CONTRIBUTE.MD#proposing-a-formspec-change) to compare these observations with the current pilot and to record evidence before proposing a contract or scoring change.
