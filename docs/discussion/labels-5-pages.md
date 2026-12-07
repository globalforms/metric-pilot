# Labels compared character by character

## The problem

Every field has a label: the caption printed next to its box. The same caption can be copied in slightly different
ways: "Date of birth / Fecha de Nacimiento" or "Date of birth/Fecha de Nacimiento".

Today the label must match the answer key exactly (only capitals and repeated spaces are forgiven). One missing space
or an added colon makes a correct field fully wrong, the same as a label copied from the wrong box.

This happens on ≈22% of forms (≈217 of 994).

## The solution

Score labels with a **text edit distance** instead of exact match:

**label score = 1 − (characters to change) / (length of the longer label)**

A small difference costs a little; a missing part or the wrong caption costs a lot.

The label score is reported on its own. Whether a field is right (its box and type) no longer depends on the label, so one missing space can no longer make a whole field wrong.

| Answer key: "Date of birth / Fecha de Nacimiento". The model writes… | Today | New score |
| --- | --- | --- |
| "Date of birth/Fecha de Nacimiento" | wrong | 0.94 |
| "Date of birth" | wrong | 0.37 |

## 1/5 · Food bank client form (US): one caption in two languages

*Source: corpus form `sha256 ed4975bb…`, page 1.*

**Form says:** "Date of birth / Fecha de Nacimiento _____________"

**Marked on the page:** the printed caption, English / Spanish; the box.

**New spec**

```json
{
  "fields": {
    "dob": {
      "type": "date",
      "label": "Date of birth / Fecha de Nacimiento",
      "evidenceIds": ["e_dob"]
    }
  },
  "evidence": {"e_dob": {"page": 1, "bbox": [54.0, 293.9, 180.5, 14.6]}}
}
```

| The model writes | Before (exact match) | Now (score 0–1) |
| --- | --- | --- |
| "Date of birth / Fecha de Nacimiento" | right | 1.00 |
| "Date of birth/Fecha de Nacimiento" | wrong | 0.94 |
| "date of birth - fecha de nacimiento" | wrong | 0.97 |
| "Date of birth" | wrong | 0.37 |

Small differences (a missing space, a dash for a slash, small letters) cost a few points instead of the whole field. Leaving out the Spanish half loses most of the score.

## 2/5 · Health fund authority form (AU): a date format printed in the caption

*Source: corpus form `sha256 05e23dfd…`, page 1.*

**Form says:** "Date of birth (DD/MM/YYYY):"

**Marked on the page:** caption; printed hint; the box.

**New spec**

```json
{
  "fields": {
    "dob": {
      "type": "date",
      "label": "Date of birth (DD/MM/YYYY)",
      "evidenceIds": ["e_dob"]
    }
  },
  "evidence": {"e_dob": {"page": 1, "bbox": [42.8, 193.4, 110.4, 11.4]}}
}
```

| The model writes | Before (exact match) | Now (score 0–1) |
| --- | --- | --- |
| "Date of birth (DD/MM/YYYY)" | right | 1.00 |
| "Date of birth (DD/MM/YYYY):" | wrong | 0.96 |
| "Date of birth" | wrong | 0.50 |

A colon added after the printed hint costs almost nothing. Dropping the hint "(DD/MM/YYYY)" loses half the score.

## 3/5 · Health questions (HK, English / Chinese): a question number in front of the caption

*Source: corpus form `sha256 19903de2…`, page 5.*

**Form says:** "5. (a) Cancer or carcinoma in situ 癌症或原位癌" · Yes 有 / No 否

**Marked on the page:** question number "5." and "(a)"; caption, English and Chinese; Yes / No tick boxes.

**New spec**

```json
{
  "fields": {
    "q5a": {
      "type": "choice",
      "label": "5. (a) Cancer or carcinoma in situ 癌症或原位癌",
      "evidenceIds": ["e_5a"]
    }
  },
  "evidence": {"e_5a": {"page": 5, "bbox": [33.7, 225.9, 139.2, 22.7]}}
}
```

| The model writes | Before (exact match) | Now (score 0–1) |
| --- | --- | --- |
| "5. (a) Cancer or carcinoma in situ 癌症或原位癌" | right | 1.00 |
| "(a) Cancer or carcinoma in situ 癌症或原位癌" | wrong | 0.93 |
| "Cancer or carcinoma in situ 癌症或原位癌" | wrong | 0.83 |
| "Cancer or carcinoma in situ" | wrong | 0.66 |

Leaving out the question number costs a little; leaving out the Chinese half of the caption costs much more.

## 4/5 · Physician statement (CA): a table cell, named by its row and its column header

*Source: corpus form `sha256 edba41b1…`, page 1.*

**Form says:** Row "Bathing" · column "On what date did the patient first require assistance (MMM/DD/YYYY)"

**Marked on the page:** row header; column header; the cell.

**New spec**

```json
{
  "fields": {
    "bathing_date": {
      "type": "date",
      "label": "Bathing / On what date did the patient first require assistance (MMM/DD/YYYY)",
      "evidenceIds": ["e_row", "e_col"]
    }
  },
  "evidence": {
    "e_row": {"page": 1, "bbox": [25.5, 661.8, 26.3, 9.4]},
    "e_col": {"page": 1, "bbox": [475.5, 629.6, 110.3, 24.5]}
  }
}
```

| The model writes | Before (exact match) | Now (score 0–1) |
| --- | --- | --- |
| "Bathing / On what date did the patient first require assistance (MMM/DD/YYYY)" | right | 1.00 |
| "Bathing - On what date did the patient first require assistance (MMM/DD/YYYY)" | wrong | 0.99 |
| "On what date did the patient first require assistance (MMM/DD/YYYY)" | wrong | 0.87 |
| "On what date did the patient first require assistance (MMM/DD/YYYY) / Bathing" | wrong | 0.74 |

No printed line names this cell, so the answer key has to pick one way to write it; we picked "row / column". Other faithful ways (column first, or a dash) are not wrong, and with edit distance they keep most of the score instead of 0. Only the row header is missing from the third answer.

## 5/5 · Takaful declaration (MY, English / Malay): short labels, and a label from the wrong box

*Source: corpus form `sha256 9fe6d162…`, page 4.*

**Form says:** "Date / Tarikh :" · "NRIC / No Kad Pengenalan :"

**Marked on the page:** date caption; date line; NRIC caption; NRIC line.

**New spec**

```json
{
  "fields": {
    "date": {
      "type": "date",
      "label": "Date / Tarikh",
      "evidenceIds": ["e_date"]
    },
    "nric": {
      "type": "text",
      "label": "NRIC / No Kad Pengenalan",
      "evidenceIds": ["e_nric"]
    }
  }
}
```

| The model writes | Before (exact match) | Now (score 0–1) |
| --- | --- | --- |
| "Date/Tarikh :" | wrong | 0.69 |
| "Date" | wrong | 0.31 |
| Labels swapped: "NRIC / No Kad Pengenalan" on the date line | wrong | 0.17 |

A short label loses a lot even for small changes: "Date/Tarikh :" differs by 4 characters out of 13. A caption from another box scores close to 0.
