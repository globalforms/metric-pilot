# Numbers

Five synthetic observations adapted from Jishu Sengupta’s discussion series. These cases isolate questions for review. Their expected behavior is a proposal unless it is verified against the current pilot scorer.

## 1/5 · Printed separator

**Synthetic source** — Total receipts: € [boxes], [two boxes].

**Case to review** — A normalized amount of 1250.50 renders as 1250,50.

## 2/5 · Fixed cents

**Synthetic source** — Equipment deposit: $ [blank].00.

**Case to review** — The written whole-dollar amount and its decimal representation can describe the same value.

## 3/5 · Printed magnitude

**Synthetic source** — Withdrawal: [boxes] 000 円.

**Case to review** — A written 205 represents 205000 yen if those trailing zeros are fixed.

## 4/5 · Percentage scale

**Synthetic source** — Ownership share (%).

**Case to review** — Use a declared convention before comparing 37.5 and 0.375.

## 5/5 · Magnitude error

**Synthetic source** — Parcel weight (kg).

**Case to review** — 7.4 and 74 differ in value even if both parse as numbers.

Use the [FormSpec change process](../../CONTRIBUTE.MD#proposing-a-formspec-change) to compare these observations with the current pilot and to record evidence before proposing a contract or scoring change.
