# Attachments

## The problem

Almost every long form asks for documents to enclose: "Please include a copy of a voided check",
"cancelled cheque / bank statement / passbook", "two passport-size photos". In our survey, 78% of forms ask for a document.

Today's spec (pilot-2) only has `text`, `date` and `choice` fields, and every field must point at a box. So:

- A document to enclose cannot be written down at all: it is not typed or ticked, and usually there is no box on the page to point at.
- "Cheque **or** statement **or** passbook" and "**two** photos" cannot be said.

A model that leaves out every requested document scores the same as one that gets them all right.

## The solution

Keep pilot-2's field shape (`label`, `section`, `role`, `regions`, `evidenceIds`) and add one field type,
**`attachment`**: a document to enclose.

- `accepts` lists the documents that count (any one of them).
- `regions` is usually empty because there is no box; the field is found by its `evidenceIds`, the printed line(s) that ask for it.
- Optional `cardinality: [min, max]` for "two photos" (the key pilot-2 already uses on choice fields).

```text
"voided_check": { "type": "attachment", "label": "Copy of a voided check", "accepts": ["Voided check"],
                  "regions": [], "evidenceIds": ["ev_voided_check"] }
```

When a document is needed only sometimes, it uses the same rules as any other field ("required when a checking account is given").

The next 5 sections each show a real form page and its spec: an inline "please include", a checklist with alternatives,
"or" rows plus "two photos", a document that depends on a tick box, and two documents behind a condition the form never asks.

## 1/5 · OneAmerica direct deposit (US): attach a voided check if you give a checking account

*Source: corpus form `sha256 02fd73…`, page 11.*

**Form says:** "Obtain this information directly from the bottom of your check. Please include a copy of a voided check."

**Marked on the page:** the line naming the document (its evidence); checking account number.

**New spec**

```json
{
  "fields": {
    "voided_check": {
      "type": "attachment",
      "label": "Copy of a voided check",
      "section": "checking",
      "accepts": ["Voided check"],
      "regions": [],
      "evidenceIds": ["ev_voided_check"]
    }
  },
  "evidence": {"ev_voided_check": {"page": 11, "bbox": [71.1, 219.6, 472.8, 10.0]}},
  "rules": [
    {
      "effect": "required",
      "when": {"field": "chk_account", "op": "answered"},
      "fields": ["voided_check"],
      "evidenceIds": ["ev_voided_check"]
    }
  ]
}
```

The document has no box on the page, so `regions` is empty and the field is found by its evidence: the printed line that asks for it. It is required once a checking account is given.

## 2/5 · ICICI Pru death claim (IN): checklist row with three accepted documents

*Source: corpus form `sha256 10fa14…`, page 1.*

**Form says:** "Copy of cancelled cheque / bank statement / bank passbook with printed account number and name of the claimant" · Yes / No

**Marked on the page:** the line naming the document (its evidence); Yes / No tick boxes.

**New spec**

```json
{
  "fields": {
    "bank_proof": {
      "type": "attachment",
      "label": "Cancelled cheque / bank statement / bank passbook",
      "accepts": ["Cancelled cheque", "Bank statement", "Bank passbook"],
      "regions": [],
      "evidenceIds": ["ev_bank_proof"]
    },
    "bank_proof_submitted": {
      "type": "choice",
      "label": "Submitted?",
      "options": {"Yes": "bank_proof_yes", "No": "bank_proof_no"},
      "regions": ["bank_proof_yes", "bank_proof_no"],
      "evidenceIds": []
    }
  },
  "regions": {
    "bank_proof_yes": {"page": 1, "bbox": [462.5, 313.8, 20.2, 11.3]},
    "bank_proof_no": {"page": 1, "bbox": [529.9, 313.8, 18.0, 11.3]}
  },
  "evidence": {"ev_bank_proof": {"page": 1, "bbox": [34.4, 313.8, 398.2, 23.2]}}
}
```

'Cheque / statement / passbook' means any one of them, so they go in `accepts`. The Yes/No ticks are an ordinary pilot-2 choice field; the document itself is a separate attachment field.

## 3/5 · Boatmasters' licence (GB): one photo ID (passport or licence or other), and two photos

*Source: corpus form `sha256 783c01…`, page 4.*

**Form says:** "Passport Or Photo Driver's Licence Or Other (see above) And Two passport-size (50 by 40 mm) photos"

**Marked on the page:** photo ID: three alternative rows; photos: two needed.

**New spec**

```json
{
  "fields": {
    "photo_id": {
      "type": "attachment",
      "label": "Photo ID",
      "accepts": ["Passport", "Photo driver's licence", "Other photo document"],
      "regions": [],
      "evidenceIds": ["ev_passport", "ev_licence", "ev_other"]
    },
    "photos": {
      "type": "attachment",
      "label": "Passport-size photos (50 by 40 mm)",
      "accepts": ["Passport-size photo"],
      "cardinality": [2, null],
      "regions": [],
      "evidenceIds": ["ev_photos"]
    }
  },
  "evidence": {
    "ev_passport": {"page": 4, "bbox": [45.2, 481.4, 42.3, 11.1]},
    "ev_licence": {"page": 4, "bbox": [45.2, 497.2, 116.5, 11.1]},
    "ev_other": {"page": 4, "bbox": [45.2, 513.8, 97.4, 11.1]},
    "ev_photos": {"page": 4, "bbox": [45.2, 528.3, 206.4, 11.1]}
  }
}
```

'Or' rows are one document with alternatives. The 'And' row is a second document. 'Two photos' sets `cardinality: [2, null]` (at least two), the same key pilot-2 already uses on choice fields.

## 4/5 · Sanlam disability claim (NA): which document depends on the account type

*Source: corpus form `sha256 900741…`, page 5.*

**Form says:** "please provide us with a cancelled cheque or a certified deposit slip in the case of a savings account"

**Marked on the page:** the sentence naming both documents (their evidence); account type tick boxes.

**New spec**

```json
{
  "fields": {
    "cancelled_cheque": {
      "type": "attachment",
      "label": "Cancelled cheque",
      "accepts": ["Cancelled cheque"],
      "regions": [],
      "evidenceIds": ["ev_bank_doc"]
    },
    "deposit_slip": {
      "type": "attachment",
      "label": "Certified deposit slip",
      "accepts": ["Certified deposit slip"],
      "regions": [],
      "evidenceIds": ["ev_bank_doc"]
    }
  },
  "evidence": {"ev_bank_doc": {"page": 5, "bbox": [43.0, 182.1, 505.7, 19.3]}},
  "rules": [
    {
      "effect": "required",
      "when": {"field": "account_type", "op": "eq", "value": "Cheque/current"},
      "fields": ["cancelled_cheque"],
      "evidenceIds": ["ev_bank_doc"]
    },
    {
      "effect": "required",
      "when": {"field": "account_type", "op": "eq", "value": "Savings"},
      "fields": ["deposit_slip"],
      "evidenceIds": ["ev_bank_doc"]
    }
  ]
}
```

This 'or' is not a free choice: the cheque is for a current account and the deposit slip for a savings account. So these are two attachment fields, each required by a rule on the account-type tick box, not one field with two `accepts`. Both cite the same sentence.

## 5/5 · AIA absolute assignment (SG): two documents, only when the owner is a company

*Source: corpus form `sha256 4e6ebd…`, page 1.*

**Form says:** "For assignor (existing policy owner - Entity): A copy of ACRA search or Certificate of Incumbency …; and Copy of ID of the authorized signatory"

**Marked on the page:** condition the form never asks; the two documents (their evidence).

**New spec**

```json
{
  "fields": {
    "company_search": {
      "type": "attachment",
      "label": "ACRA search or Certificate of Incumbency",
      "accepts": ["ACRA search", "Certificate of Incumbency"],
      "regions": [],
      "evidenceIds": ["ev_acra"]
    },
    "signatory_id": {
      "type": "attachment",
      "label": "Copy of ID of the authorized signatory",
      "accepts": ["ID of the authorized signatory"],
      "regions": [],
      "evidenceIds": ["ev_signatory_id"]
    }
  },
  "evidence": {
    "ev_acra": {"page": 1, "bbox": [51.2, 638.5, 362.8, 10.9]},
    "ev_signatory_id": {"page": 1, "bbox": [51.2, 648.1, 500.2, 20.5]},
    "ev_entity": {"page": 1, "bbox": [38.3, 624.0, 261.7, 12.0]}
  },
  "rules": [
    {
      "effect": "required",
      "when": {"printed": "the existing policy owner is an entity"},
      "fields": ["company_search", "signatory_id"],
      "evidenceIds": ["ev_entity"]
    }
  ]
}
```

'; and' joins two separate documents, so two attachment fields; 'or' inside a line is alternatives, so `accepts`. The form never asks whether the owner is a company, so the condition is printed text. 'Dated within last 6 months' is a quality of the document and is out of scope.
