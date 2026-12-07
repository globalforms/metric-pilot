# Repeating blocks

## The problem

Many forms print the same block of questions several times: Beneficiary 1, 2, 3; a table with one row per owner;
"use an extra sheet if you have more children". Often the form also says how many are allowed ("maximum 5"),
or that the order matters ("in order of priority").

Today's spec (pilot-2) has no way to say "this is one block, printed several times". So the same question has to be
written once per printed copy: `b1_name`, `b2_name`, `b3_name`. That causes three problems:

- Nothing says these three fields are the same question.
- Nothing says how many copies are allowed, or that more can be added on an extra sheet. A 4th beneficiary has no field to go in.
- A model that gets the repetition wrong (e.g. misses that more are allowed) scores exactly the same as one that gets it right.

## The solution

Keep the spec exactly as it is, and add two small things:

1. **Mark the block as repeating.** The section gets `"repeat": {"min", "max", "ordered"}`:
   how many copies must be filled, how many are allowed (the printed number, or `null` if the form allows more),
   and whether the order matters (only when the form says so).
2. **Write each question once, and list its boxes in copy order.** The field's `regions` list holds one box per copy:
   the 1st box is copy 1, the 2nd is copy 2, and so on. A tick box does the same for each option.

Example: the beneficiary's name, printed three times across pages 9 and 10.

```text
"sections": { "beneficiary": { "title": "Option beneficiary", "repeat": { "min": 1, "max": null, "ordered": false } } },
"fields":   { "ben_name": { "type": "text", "label": "Beneficiary's name", "section": "beneficiary",
                            "regions": ["ben_name_1", "ben_name_2", "ben_name_3"] } },
"regions":  { "ben_name_1": { "page": 9,  "bbox": [71.9, 448.2, 243.3, 13.0] },
              "ben_name_2": { "page": 10, "bbox": [72.2, 193.8, 243.8, 13.0] },
              "ben_name_3": { "page": 10, "bbox": [72.1, 439.5, 243.9, 12.5] } }
```

An answer for the 2nd beneficiary is `ben_name[2]`. A 4th beneficiary written on an extra copy of the form is
`ben_name[4]`, which is allowed because `max` is `null`.

The next 5 sections each show a real form page and its spec.

## 1/5 · CalSTRS retirement (US): beneficiaries, 3 printed, more allowed

*Source: corpus form `sha256 ff4de4…`, page 9.*

**Form says:** "Use additional copies of the form if you wish to designate more than three option beneficiaries"

**Marked on the page:** copy 1 (copies 2–3 on p10); text that sets max / order / total.

**New spec**

```json
{
  "sections": {
    "beneficiary": {
      "title": "Option beneficiary",
      "parent": "compound",
      "repeat": {"min": 1, "max": null, "ordered": false}
    }
  },
  "fields": {
    "ben_name": {
      "type": "text",
      "label": "Beneficiary's name",
      "section": "beneficiary",
      "regions": ["ben_name_1", "ben_name_2", "ben_name_3"]
    },
    "ben_member": {
      "type": "choice",
      "label": "Member of CalSTRS",
      "section": "beneficiary",
      "options": {
        "Yes": ["ben_member_yes_1", "ben_member_yes_2", "ben_member_yes_3"],
        "No": ["ben_member_no_1", "ben_member_no_2", "ben_member_no_3"]
      },
      "regions": [
        "ben_member_yes_1",
        "ben_member_no_1",
        "ben_member_yes_2",
        "ben_member_no_2",
        "ben_member_yes_3",
        "ben_member_no_3"
      ]
    }
  },
  "regions": {
    "ben_name_1": {"page": 9, "bbox": [71.9, 448.2, 243.3, 13.0]},
    "ben_name_2": {"page": 10, "bbox": [72.2, 193.8, 243.8, 13.0]},
    "ben_name_3": {"page": 10, "bbox": [72.1, 439.5, 243.9, 12.5]},
    "ben_member_yes_1": {"page": 9, "bbox": [180.4, 536.7, 7.7, 7.7]},
    "ben_member_no_1": {"page": 9, "bbox": [221.7, 536.8, 7.4, 7.4]},
    "ben_member_yes_2": {"page": 10, "bbox": [180.4, 282.6, 7.7, 7.6]},
    "ben_member_no_2": {"page": 10, "bbox": [221.6, 282.7, 7.4, 7.4]},
    "ben_member_yes_3": {"page": 10, "bbox": [180.4, 527.6, 7.7, 7.7]},
    "ben_member_no_3": {"page": 10, "bbox": [221.7, 527.7, 7.4, 7.4]}
  }
}
```

Copy 1 is on this page; copies 2 and 3 are on page 10 (same field, 2nd and 3rd box in each list). max: null because the form allows extra copies. pilot-2 needed 3 separate fields per question (b1_name, b2_name, b3_name) and could not say a 4th is allowed.

## 2/5 · Kuwait bank licence application: owners table, rows can be added

*Source: corpus form `sha256 20b2c8…`, page 10.*

**Form says:** "Provide details of the main owners … (rows can be added as needed)"

**Marked on the page:** copy 1; copy 2; text that sets max / order / total.

**New spec**

```json
{
  "sections": {
    "owner": {
      "title": "Main owners",
      "parent": "ownership",
      "repeat": {"min": 0, "max": null, "ordered": false}
    }
  },
  "fields": {
    "owner_name": {
      "type": "text",
      "label": "Name of the Owner",
      "section": "owner",
      "regions": ["owner_name_1", "owner_name_2"]
    },
    "owner_stake": {
      "type": "text",
      "label": "Equity Stake",
      "section": "owner",
      "regions": ["owner_stake_1", "owner_stake_2"]
    }
  },
  "regions": {
    "owner_name_1": {"page": 10, "bbox": [93, 341.8, 204, 21.5]},
    "owner_stake_1": {"page": 10, "bbox": [297, 341.8, 225, 21.5]},
    "owner_name_2": {"page": 10, "bbox": [93, 363.3, 204, 21.3]},
    "owner_stake_2": {"page": 10, "bbox": [297, 363.3, 225, 21.3]}
  }
}
```

Two rows printed, so each field lists 2 boxes. max: null because rows can be added; an owner typed in row 3 is owner_name[3] and is valid.

## 3/5 · Hang Seng loan (HK): balance transfers, 3 printed, max 5, ordered

*Source: corpus form `sha256 062bc9…`, page 3.*

**Form says:** "Maximum 5 balance transfer accounts" · "according to settlement priority"

**Marked on the page:** copy 1; copy 2; copy 3; text that sets max / order / total.

**New spec**

```json
{
  "sections": {
    "transfer": {
      "title": "Balance transfer account",
      "repeat": {"min": 0, "max": 5, "ordered": true}
    }
  },
  "fields": {
    "bt_bank": {
      "type": "text",
      "label": "Name of Bank/Financial Institution",
      "section": "transfer",
      "regions": ["bt_bank_1", "bt_bank_2", "bt_bank_3"]
    },
    "bt_facility": {
      "type": "choice",
      "label": "Type of Credit Facility",
      "section": "transfer",
      "options": {
        "Loan": ["bt_loan_1", "bt_loan_2", "bt_loan_3"],
        "Credit Card": ["bt_card_1", "bt_card_2", "bt_card_3"],
        "Overdraft": ["bt_od_1", "bt_od_2", "bt_od_3"]
      },
      "regions": [
        "bt_loan_1",
        "bt_card_1",
        "bt_od_1",
        "bt_loan_2",
        "bt_card_2",
        "bt_od_2",
        "bt_loan_3",
        "bt_card_3",
        "bt_od_3"
      ]
    },
    "bt_amount": {
      "type": "text",
      "label": "Transfer Amount HK$",
      "section": "transfer",
      "regions": ["bt_amount_1", "bt_amount_2", "bt_amount_3"]
    }
  },
  "regions": {
    "bt_bank_1": {"page": 3, "bbox": [159.4, 320.0, 150.6, 15.6]},
    "bt_loan_1": {"page": 3, "bbox": [129.2, 346.7, 8.8, 8.6]},
    "bt_card_1": {"page": 3, "bbox": [170.4, 346.7, 8.8, 8.6]},
    "bt_od_1": {"page": 3, "bbox": [232.1, 346.7, 8.8, 8.6]},
    "bt_amount_1": {"page": 3, "bbox": [394.8, 339.9, 163.3, 15.6]},
    "bt_bank_2": {"page": 3, "bbox": [159.4, 359.7, 150.6, 15.6]},
    "bt_loan_2": {"page": 3, "bbox": [129.2, 386.6, 8.8, 8.6]},
    "bt_card_2": {"page": 3, "bbox": [170.4, 386.6, 8.8, 8.6]},
    "bt_od_2": {"page": 3, "bbox": [232.1, 386.6, 8.8, 8.6]},
    "bt_amount_2": {"page": 3, "bbox": [394.8, 380.0, 163.3, 15.6]},
    "bt_bank_3": {"page": 3, "bbox": [159.4, 399.7, 150.6, 15.6]},
    "bt_loan_3": {"page": 3, "bbox": [129.2, 426.3, 8.8, 8.6]},
    "bt_card_3": {"page": 3, "bbox": [170.4, 426.3, 8.8, 8.6]},
    "bt_od_3": {"page": 3, "bbox": [232.1, 426.3, 8.8, 8.6]},
    "bt_amount_3": {"page": 3, "bbox": [394.8, 419.7, 163.3, 15.6]}
  }
}
```

max: 5 with 3 printed, so copies 4 and 5 are valid but have no box. ordered: true because the form says the order is the settlement priority. A tick box inside a copy: each option lists one box per copy.

## 4/5 · Bank nomination (IN): 4 nominee rows, max 4, total 100%

*Source: corpus form `sha256 7a6bfc…`, page 16.*

**Form says:** "not exceeding four" · "Total percentage across all nominees in column (H) must equal 100%"

**Marked on the page:** copy 1; copy 2; copy 3; copy 4; text that sets max / order / total.

**New spec**

```json
{
  "sections": {
    "nominee": {
      "title": "Nomination details",
      "repeat": {"min": 0, "max": 4, "ordered": true}
    }
  },
  "fields": {
    "nominee_name": {
      "type": "text",
      "label": "Name of Nominee (B)",
      "section": "nominee",
      "regions": [
        "nominee_name_1",
        "nominee_name_2",
        "nominee_name_3",
        "nominee_name_4"
      ]
    },
    "nominee_age": {
      "type": "text",
      "label": "Age (Years) (F)",
      "section": "nominee",
      "regions": [
        "nominee_age_1",
        "nominee_age_2",
        "nominee_age_3",
        "nominee_age_4"
      ]
    },
    "nominee_share": {
      "type": "text",
      "label": "Proportion of deposit % (H)",
      "section": "nominee",
      "regions": [
        "nominee_share_1",
        "nominee_share_2",
        "nominee_share_3",
        "nominee_share_4"
      ]
    }
  },
  "regions": {
    "nominee_name_1": {"page": 16, "bbox": [62.5, 532.6, 66.0, 39.6]},
    "nominee_age_1": {"page": 16, "bbox": [356.0, 532.6, 37.5, 39.6]},
    "nominee_share_1": {"page": 16, "bbox": [468.5, 532.6, 83.5, 39.6]},
    "nominee_name_2": {"page": 16, "bbox": [62.5, 572.2, 66.0, 39.6]},
    "nominee_age_2": {"page": 16, "bbox": [356.0, 572.2, 37.5, 39.6]},
    "nominee_share_2": {"page": 16, "bbox": [468.5, 572.2, 83.5, 39.6]},
    "nominee_name_3": {"page": 16, "bbox": [62.5, 611.8, 66.0, 39.6]},
    "nominee_age_3": {"page": 16, "bbox": [356.0, 611.8, 37.5, 39.6]},
    "nominee_share_3": {"page": 16, "bbox": [468.5, 611.8, 83.5, 39.6]},
    "nominee_name_4": {"page": 16, "bbox": [62.5, 651.3, 66.0, 39.6]},
    "nominee_age_4": {"page": 16, "bbox": [356.0, 651.3, 37.5, 39.6]},
    "nominee_share_4": {"page": 16, "bbox": [468.5, 651.3, 83.5, 39.6]}
  },
  "validations": [
    {
      "kind": "sum",
      "fields": ["nominee_share"],
      "op": "eq",
      "value": 100
    }
  ]
}
```

4 rows printed and 'not exceeding four', so max: 4. The sum is over every copy of nominee_share. 

## 5/5 · Blue Shield application (US, Spanish): dependent children, 8 printed over 2 pages

*Source: corpus form `sha256 0f132b…`, page 5.*

**Form says:** "hijos … menores de 26 años" · "utilice una hoja adicional" (use an extra sheet)

**Marked on the page:** copy 1; copy 2; copy 3; copy 4 (5–8 on p6); text that sets max / order / total.

**New spec**

```json
{
  "sections": {
    "child": {
      "title": "Hijo dependiente",
      "repeat": {"min": 0, "max": null, "ordered": false}
    }
  },
  "fields": {
    "child_first_name": {
      "type": "text",
      "label": "Primer nombre",
      "section": "child",
      "regions": [
        "child_first_name_1",
        "child_first_name_2",
        "child_first_name_3",
        "child_first_name_4",
        "child_first_name_5",
        "child_first_name_6",
        "child_first_name_7",
        "child_first_name_8"
      ]
    },
    "child_dob": {
      "type": "date",
      "label": "Fecha de nacimiento",
      "section": "child",
      "regions": [
        "child_dob_1",
        "child_dob_2",
        "child_dob_3",
        "child_dob_4",
        "child_dob_5",
        "child_dob_6",
        "child_dob_7",
        "child_dob_8"
      ]
    }
  },
  "regions": {
    "child_first_name_1": {"page": 5, "bbox": [128.1, 174.1, 138.9, 14.2]},
    "child_dob_1": {"page": 5, "bbox": [375.3, 109.6, 198.0, 14.2]},
    "child_first_name_2": {"page": 5, "bbox": [128.8, 332.1, 138.9, 14.2]},
    "child_dob_2": {"page": 5, "bbox": [377.8, 267.1, 198.0, 14.2]},
    "child_first_name_3": {"page": 5, "bbox": [130.9, 489.4, 138.9, 14.2]},
    "child_dob_3": {"page": 5, "bbox": [377.3, 424.7, 198.0, 14.2]},
    "child_first_name_4": {"page": 5, "bbox": [128.7, 650.1, 138.9, 14.2]},
    "child_dob_4": {"page": 5, "bbox": [376.6, 585.1, 198.0, 14.2]},
    "child_first_name_5": {"page": 6, "bbox": [127.0, 151.8, 138.9, 14.2]},
    "child_dob_5": {"page": 6, "bbox": [378.5, 86.7, 198.0, 14.2]},
    "child_first_name_6": {"page": 6, "bbox": [126.8, 319.1, 138.9, 14.2]},
    "child_dob_6": {"page": 6, "bbox": [378.0, 254.3, 198.0, 14.2]},
    "child_first_name_7": {"page": 6, "bbox": [127.5, 487.7, 138.9, 14.2]},
    "child_dob_7": {"page": 6, "bbox": [377.8, 422.0, 198.0, 14.2]},
    "child_first_name_8": {"page": 6, "bbox": [128.0, 678.8, 138.9, 14.2]},
    "child_dob_8": {"page": 6, "bbox": [378.8, 613.6, 198.0, 14.2]}
  }
}
```

Copies 1–4 are on this page, 5–8 on page 6: the lists simply continue across the page break. max: null because an extra sheet is allowed.
