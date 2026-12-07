# Units of a value

## The problem

Many forms print the unit or currency of an answer near the box, not in the question: "Alle Angaben in mm!" (all figures
in mm) in a corner, "Amount claimed NZ$" in a column header, "Weight:\_\_\_\_\_\_ kgs" after the blank.

Today's spec (pilot-2) has no place to write this down:

- its checks on answers cover only date format, length, digits and checksums, not units;
- so the unit of a box, or the currency behind a bare "$", is never part of the answer key.

So a model that reads centimetres where the form says millimetres, or US dollars on a Jamaican loan, scores the same as one
that gets it right.

About 14% of forms (≈135/994) print a unit or currency for an answer.

## The solution

Keep the spec as it is, and add one new kind of check, `unit`:

1. It names the unit and the boxes it applies to, and points to where the form prints it. One record can cover many boxes
   (a note, a column).
2. The unit comes from a fixed list: currency codes (USD, NZD, JMD …), %, and units such as mm, cm, kg, mL, °C (written Cel),
   years, months. Printed spellings are tidied up: "kgs" → kg, "ml" → mL.
3. A currency is named from the form's own text: a code or name, a symbol that means one currency (€, ₹), or a country named
   on the form (a US state or postcode counts). Otherwise the bare symbol stays ("$").

The model is counted right only if it gives the same unit for the same box. The same page written both ways:

```text
pilot-2:  "validations": []
new:      "validations": [ { "kind": "unit", "unit": "mm", "fields": ["p", "e", "g1", …], "evidenceIds": ["e_mm"] } ]
```

The next 5 sections each show a real form page: (1) one note for eight boxes; (2) a currency in a column header; (3) "$" made
clear by the country the form names; (4) "$" made clear by a US address; (5) kg and cm after the blanks.

## 1/5 · Sail measurement sheet (DE): one note says mm for all eight boxes

*Source: corpus form `sha256 6bf37139…`, page 1.*

**Form says:** "Alle Angaben in mm!" (All figures in mm!) · "max. Vorliek Großsegel" · "Durchmesser Vorliek-Keder"

**Marked on the page:** the printed unit (one note in the corner); the 8 boxes it applies to.

**New spec**

```json
{
  "evidence": {"e_mm": {"page": 1, "bbox": [500.8, 156.4, 73.3, 10.6]}},
  "validations": [
    {
      "kind": "unit",
      "unit": "mm",
      "fields": ["p", "e", "g1", "g2", "g3", "g4", "g5", "keder"],
      "evidenceIds": ["e_mm"]
    }
  ]
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| mm for the 8 boxes | right (not checked) | right |
| cm for the 8 boxes | right (not checked) | wrong (8 boxes) |
| no unit at all | right (not checked) | wrong (unit missed) |

None of the row captions mentions a unit; only the red note in the corner says the numbers are millimetres. One unit record covers all eight boxes and points to that note. The boxes themselves are written as before.

## 2/5 · Cargo claim (NZ): the currency is in the column header, each box shows only "$"

*Source: corpus form `sha256 11700348…`, page 2.*

**Form says:** "Amount claimed NZ$" … "$" (in each row) … "Total amount claimed NZ$"

**Marked on the page:** the printed currency (header and total); 7 row amounts and the total.

**New spec**

```json
{
  "evidence": {
    "e_nzd_col": {"page": 2, "bbox": [494.5, 628.0, 14.7, 9.3]},
    "e_nzd_total": {"page": 2, "bbox": [467.9, 767.8, 14.6, 9.2]}
  },
  "validations": [
    {
      "kind": "unit",
      "unit": "NZD",
      "fields": ["amount", "total"],
      "evidenceIds": ["e_nzd_col", "e_nzd_total"]
    }
  ]
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| NZD | right (not checked) | right |
| "$" (copied from a box) | right (not checked) | wrong |
| USD | right (not checked) | wrong |

Each box only prints "$", but the column header and the total say NZ$, so the currency is New Zealand dollars (NZD). The seven rows are one repeating question, so the record names it once, plus the total.

## 3/5 · Credit union loan (JM): "$" by the box means Jamaican dollars, because the form names Jamaica

*Source: corpus form `sha256 a7d7a14a…`, page 2.*

**Form says:** "Amount Borrowed $" · "Terms $" · "($ . )" · "___ % per month" · "…leave Jamaica without giving at least six months notice"

**Marked on the page:** printed unit ($, %); the country named on the form; answer boxes.

**New spec**

```json
{
  "validations": [
    {
      "kind": "unit",
      "unit": "JMD",
      "fields": ["borrowed", "terms", "sum_figures"],
      "evidenceIds": ["e_dollar1", "e_dollar2", "e_dollar3", "e_jamaica"]
    },
    {
      "kind": "unit",
      "unit": "%",
      "fields": ["rate"],
      "evidenceIds": ["e_pct"]
    }
  ]
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| JMD for the 3 amounts | right (not checked) | right |
| USD for the 3 amounts | right (not checked) | wrong |
| % for the rate | right (not checked) | right |

"$" alone could be many currencies, but the small print says "leave Jamaica", so it is Jamaican dollars (JMD), and the record points to that line too. The rate box gets %; "per month" stays in the question's label.

## 4/5 · Marina dockage agreement (US): "$" by the box; a US state in the address makes it US dollars

*Source: corpus form `sha256 861549f9…`, page 1.*

**Form says:** "Payment Authorized $___" · "Three Mile Harbor, East Hampton, NY 11937"

**Marked on the page:** printed unit ($); answer box; the address: a US state and postcode.

**New spec**

```json
{
  "evidence": {
    "e_dollar": {"page": 1, "bbox": [126.4, 592.7, 5.9, 10.7]},
    "e_ny": {"page": 1, "bbox": [88.0, 46.2, 436.0, 13.3]}
  },
  "validations": [
    {
      "kind": "unit",
      "unit": "USD",
      "fields": ["paid"],
      "evidenceIds": ["e_dollar", "e_ny"]
    }
  ]
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| USD | right (not checked) | right |
| "$" (left as printed) | right (not checked) | wrong |

The form never writes "USA", but its address gives a US state and postcode (NY 11937), which counts as naming the country. So the "$" is US dollars (USD). With no such clue at all, the record would keep the bare "$".

## 5/5 · Lifestyle questionnaire (ZW): "kgs" and "cm" after the blanks, and BMI with no unit

*Source: corpus form `sha256 1f4c3b38…`, page 1.*

**Form says:** "CURRENT WEIGHT AND HEIGHT" · "Weight:______ kgs Height:____cm BMI______"

**Marked on the page:** printed unit (after the blank); blanks with a unit; blank with no unit.

**New spec**

```json
{
  "validations": [
    {
      "kind": "unit",
      "unit": "kg",
      "fields": ["weight"],
      "evidenceIds": ["e_kgs"]
    },
    {
      "kind": "unit",
      "unit": "cm",
      "fields": ["height"],
      "evidenceIds": ["e_cm"]
    }
  ]
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| kg for weight, cm for height | right (not checked) | right |
| "kgs" for weight | right (not checked) | wrong (use kg) |
| a unit for BMI | right (not checked) | wrong (none printed) |

The printed "kgs" is written as the standard code kg. BMI has no printed unit, so it gets no record, and adding one is counted wrong. A filling test can now give the weight in pounds and check the model converts it (154 lb → 69.9 kg).
