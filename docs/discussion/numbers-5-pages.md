# Numbers compared as text

## The problem

Many forms ask for an amount, a count, a weight or a percentage: "Totaal van de inkomsten: EUR [ ][ ],[ ]",
"TOTAL DEPOSIT AT TIME OF CASTING: $\_\_\_\_.00", "Percentage of Ownership (%)". About a quarter of forms do: ≈25% of forms (≈250/994).

Today's spec (pilot-2) scores a filled-in number by comparing it with the answer key **as text**. So:

- "2450.50" against 2450.5 is counted wrong, and even 25.0 against 25 is counted wrong: same number, different text;
- when the form prints part of the number ("[ ][ ][ ]000円", "$\_\_\_\_.00"), nothing says whether the answer key holds
  what goes in the boxes (500) or the amount the form means (500000).

So a model that writes the right number scores the same as one that writes a wrong one, depending only on how it formats it.

## The solution

Keep the spec as it is, and change two things:

1. **The answer key stores the number itself, as the full amount.** 500000 for "[ ][ ][ ]000円", 234 for "$234.00",
   25 for 25 %. Account, phone and policy numbers stay text.
2. **The score compares numbers, not text.** "2450.50" and 2450.5 are the same number, so the answer counts as right.
   "$234" or "2.450,50" are not plain numbers (only digits, an optional minus and a "." for decimals are), so they stay
   wrong. An answer off by ×10, ×100 or ×1000 is still wrong, but it is marked "off by a power of ten", so the report
   can show how often a model misreads the layout (a printed comma, printed zeros).

The same answer key written both ways:

```text
pilot-2:  "expected": { "amount": { "value": "500" } }      the boxes? or "500000"? or "500,000"? all different text
new:      "expected": { "amount": { "value": 500000 } }     the full amount, a number; 500000.0 also counts as right
```

The next 5 sections each show a real form page, its answer key, and how some answers were counted before and now:
(1) a printed comma, and the Belgian way of writing it; (2) "$\_\_\_\_.00"; (3) "000円"; (4) a percentage; (5) a weight read ten times too big.

## 1/5 · Solidaris income statement (BE): a printed comma before the cents

*Source: corpus form `sha256 4c9b15f1…`, page 2.*

**Form says:** "Totaal van de inkomsten: EUR" then 8 boxes, a printed comma, 2 boxes

**Marked on the page:** label; boxes (one region); pre-printed decimal comma.

**New spec**

```json
{
  "fields": {
    "tot": {
      "type": "text",
      "label": "Totaal van de inkomsten: EUR",
      "regions": ["r_tot"]
    }
  },
  "regions": {"r_tot": {"page": 2, "bbox": [364.0, 435.7, 185.3, 18.0]}},
  "expected": {"tot": {"value": 2450.5}}
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| "2450.50" | wrong (text differs) | right |
| 2450.5 | right | right |
| "2.450,50" | wrong | wrong (not plain number) |
| "245050" | wrong | wrong (×100 off) |

The person writes 2450 and 50 in the boxes; the answer key stores the amount, 2450.5. "2450.50" is the same number, so it now counts as right. The Belgian way of writing it, "2.450,50", is not a plain number and stays wrong; reading the comma away gives 245050, which is wrong and marked as off by ×100.

## 2/5 · Orthotics agreement (likely US): "$____.00", the cents are printed

*Source: corpus form `sha256 0215d2aa…`, page 1.*

**Form says:** "Today I am putting down a $159.00 deposit …" · "TOTAL DEPOSIT AT TIME OF CASTING: $________.00."

**Marked on the page:** label and $; blank (region); pre-printed ".00".

**New spec**

```json
{
  "fields": {
    "deposit": {
      "type": "text",
      "label": "TOTAL DEPOSIT AT TIME OF CASTING: $",
      "regions": ["r_deposit"]
    }
  },
  "regions": {"r_deposit": {"page": 1, "bbox": [255.0, 587.9, 48.8, 15.8]}},
  "expected": {"deposit": {"value": 234}}
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| "234.00" | wrong (text differs) | right |
| 234.0 | wrong (text differs) | right |
| "$234.00" | wrong | wrong (not plain number) |

E.g. a $159 deposit plus the $75 casting charge: 234. The ".00" is printed, so the answer key is simply 234. "234.00" and 234.0 are the same number and now count as right; "$234.00" is not a plain number and stays wrong.

## 3/5 · Savings withdrawal (JP): "000円" printed after the boxes

*Source: corpus form `sha256 26cfcd2d…`, page 1.*

**Form says:** "払出 金額" boxes, then printed "0 0 0 円" (the form's red sample fills 5 0 0)

**Marked on the page:** label (amount); boxes to write in; pre-printed 000; 円 (yen).

**New spec**

```json
{
  "fields": {
    "amount": {"type": "text", "label": "払出 金額", "regions": ["r_amount"]}
  },
  "regions": {"r_amount": {"page": 1, "bbox": [279.1, 291.5, 99.5, 24.5]}},
  "expected": {"amount": {"value": 500000}}
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| 500000 | right | right |
| 500 | wrong | wrong (÷1000 off) |
| "500,000" | wrong | wrong (not plain number) |

The boxes count thousands: the person writes 500 and the form means ¥500,000. The answer key stores the full amount, 500000. A model that answers 500 copied the boxes: it is wrong, and marked as off by ÷1000, so the report can show it misread the layout.

## 4/5 · Business KYC form (BW): a percentage

*Source: corpus form `sha256 81a0cea9…`, page 4.*

**Form says:** "Percentage of Ownership (%)"

**Marked on the page:** label with (%); short blank (region).

**New spec**

```json
{
  "fields": {
    "own_pct": {
      "type": "text",
      "label": "Percentage of Ownership (%)",
      "regions": ["r_own_pct"]
    }
  },
  "regions": {"r_own_pct": {"page": 4, "bbox": [543.6, 152.5, 16.4, 12.5]}},
  "expected": {"own_pct": {"value": 25}}
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| 25.0 | wrong (text differs) | right |
| "25" | right | right |
| "25%" | wrong | wrong (not plain number) |
| 0.25 | wrong | wrong (÷100 off) |

E.g. the beneficiary owns a quarter of the business. The answer key stores 25, the number as printed next to "(%)", not 0.25. Before, even 25.0 was counted wrong against 25. "25%" stays wrong; 0.25 is wrong and marked as off by ÷100.

## 5/5 · Medical scheme wellness form (ZA): a weight read ten times too big

*Source: corpus form `sha256 6009c9ca…`, page 2.*

**Form says:** "Weight: ,  Height cm:  Blood pressure: /"

**Marked on the page:** label; box (region); pre-printed decimal comma.

**New spec**

```json
{
  "fields": {
    "weight": {"type": "text", "label": "Weight:", "regions": ["r_weight"]}
  },
  "regions": {"r_weight": {"page": 2, "bbox": [190.2, 399.4, 113.4, 19.8]}},
  "expected": {"weight": {"value": 72.5}}
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| "72.50" | wrong (text differs) | right |
| 725 | wrong | wrong (×10 off) |
| 7.25 | wrong | wrong (÷10 off) |

E.g. 72,5 kg, written around the printed comma; the answer key stores 72.5. A model that ignores the comma writes 725, one that moves it writes 7.25: both are wrong and marked as off by a power of ten, which tells a layout misread apart from a wrong weight.
