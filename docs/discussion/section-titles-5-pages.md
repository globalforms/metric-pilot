# Section titles: whose data is this?

## The problem

Many forms ask the same questions twice under different headings: "Name, Address" under "Applicant's details" and
again under "Details of person lodging this application"; "Full Name:" under "Client Information" and under
"Deceased Information". The captions are the same; only the heading says whose data the block holds.

Today's spec (pilot-2) gives every section a `title`, but:

- the score never looks at it: only which fields are grouped together is checked;
- nothing says what the title should be, so an annotator may write the heading, shorten it, or make one up.

So a model that swaps "Applicant" and "Lodger" scores the same as one that gets them right.

This affects ≈8% of forms (82/994).

## The solution

Keep the spec as it is, and:

1. **The title is the printed heading, word for word**, in the form's own language, pointing at where it is printed.
   A block with no printed heading gets an empty title `""`.
2. **Check each block's title.** It counts as right if its words are the heading's words, or a part of them
   (words split at spaces and punctuation), and it fits its own block better than any other block. A block with an
   empty title is not checked. How fields are grouped is scored exactly as before.

The same two blocks written both ways:

```text
pilot-2: "sec_a": {"title": "Applicant",                       "evidenceIds": []}
         "sec_b": {"title": "Other person",                    "evidenceIds": []}
new:     "sec_a": {"title": "Section A Applicant's details (…)", "evidenceIds": ["ev_sec_a"]}
         "sec_b": {"title": "Section B Details of person lodging this application", "evidenceIds": ["ev_sec_b"]}
```

The next 5 sections each show a real form page: (1) two headings swapped; (2) a shortened heading, and a copied one;
(3) a vague title that fits both blocks; (4) Japanese, where only near-exact titles count; (5) a box with no heading.

## 1/5 · ANZ international draft (WS): same captions, only the heading says whose they are

*Source: corpus form `sha256 69333ce3…`, page 1.*

**Form says:** "Section A Applicant's details (and payment is made in respect of cash)" … "Section B Details of person lodging this application"

**Marked on the page:** heading of block A; heading of block B; the same caption "Name" in both.

**New spec**

```json
{
  "sections": {
    "sec_a": {
      "title": "Section A Applicant's details (and payment is made in respect of cash)",
      "evidenceIds": ["ev_sec_a"]
    },
    "sec_b": {
      "title": "Section B Details of person lodging this application",
      "evidenceIds": ["ev_sec_b"]
    }
  },
  "evidence": {
    "ev_sec_a": {"page": 1, "bbox": [27.2, 185.9, 352.1, 12.1]},
    "ev_sec_b": {"page": 1, "bbox": [27.2, 305.1, 286.5, 12.1]}
  },
  "fields": {
    "a_name": {"label": "Name", "section": "sec_a"},
    "a_address": {"label": "Address", "section": "sec_a"},
    "b_name": {"label": "Name", "section": "sec_b"},
    "b_address": {"label": "Address", "section": "sec_b"}
  }
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| Block A: "Section A Applicant's details (…)" | right (not checked) | right |
| Block A: "Section B Details of person lodging …" | right (not checked) | wrong (other block's title) |
| Block B: "Section A Applicant's details (…)" | right (not checked) | wrong (other block's title) |

Both blocks ask Name and Address; only the heading says whether it is the applicant's or the lodger's. Before, a model that swapped the two headings was counted fully right. Now each block's title is checked against the printed heading.

## 2/5 · Cohabitant declaration (BE, French): two headings that differ by one word

*Source: corpus form `sha256 cdcf1434…`, page 1.*

**Form says:** "Rubrique 1: Données du membre du ménage IM" … "Rubrique 2: Données du cohabitant"

**Marked on the page:** heading of Rubrique 1; heading of Rubrique 2; "Prénom" boxes, one per person.

**New spec**

```json
{
  "sections": {
    "rub1": {
      "title": "Rubrique 1: Données du membre du ménage IM",
      "evidenceIds": ["ev_rub1"]
    },
    "rub2": {
      "title": "Rubrique 2: Données du cohabitant",
      "evidenceIds": ["ev_rub2"]
    }
  },
  "evidence": {
    "ev_rub1": {"page": 1, "bbox": [64.1, 139.5, 272.5, 12.1]},
    "ev_rub2": {"page": 1, "bbox": [64.4, 312.5, 203.4, 11.9]}
  },
  "fields": {
    "m_prenom": {"label": "Prénom:", "section": "rub1"},
    "m_nom": {"label": "Nom:", "section": "rub1"},
    "c_prenom": {"label": "Prénom:", "section": "rub2"},
    "c_nom": {"label": "Nom:", "section": "rub2"}
  }
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| Rubrique 1: "Données du membre du ménage" | right (not checked) | right |
| Rubrique 2: "Données du cohabitant" | right (not checked) | right |
| Rubrique 2: "Données du membre du ménage" | right (not checked) | wrong (other block's title) |

A shortened heading still counts as long as its words are part of this heading and of no other. Copying the household member's heading onto the cohabitant's block is wrong, although the first names land in the right boxes either way.

## 3/5 · Tombstone order form (FSG): a vague title that fits both blocks earns nothing

*Source: corpus form `sha256 759b9f90…`, page 1.*

**Form says:** "Client Information" · "Full Name:" … "Deceased Information" · "Full Name:"

**Marked on the page:** heading of the client block; heading of the deceased block; the same caption "Full Name:" in both.

**New spec**

```json
{
  "sections": {
    "client": {"title": "Client Information", "evidenceIds": ["ev_client"]},
    "deceased": {"title": "Deceased Information", "evidenceIds": ["ev_deceased"]}
  },
  "evidence": {
    "ev_client": {"page": 1, "bbox": [78.0, 129.0, 119.8, 19.3]},
    "ev_deceased": {"page": 1, "bbox": [78.0, 267.0, 146.3, 19.3]}
  },
  "fields": {
    "c_full_name": {"label": "Full Name:", "section": "client"},
    "c_id_number": {"label": "ID Number:", "section": "client"},
    "d_full_name": {"label": "Full Name:", "section": "deceased"},
    "d_death": {"label": "Date of Death:", "section": "deceased"}
  }
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| Client block: "Client Information" | right (not checked) | right |
| Client block: "Information" | right (not checked) | wrong (fits both blocks) |
| Client block: "Client / Deceased Information" | right (not checked) | wrong (fits both blocks) |

A title only counts if it fits its own block better than any other block. "Information" or a title naming both parties fits both headings equally, so it does not say whose "Full Name" this is, and is counted wrong.

## 4/5 · Calibration / repair request (JP): customer and dealer blocks, and the limit

*Source: corpus form `sha256 12588b58…`, page 1.*

**Form says:** "[お客様情報]" 貴社名(エンドユーザー殿) … 部署名 … "[経由先]" 代理店/お取扱商社名 … 部署名

**Marked on the page:** heading: customer; heading: dealer (経由先); the same caption 部署名 in both.

**New spec**

```json
{
  "sections": {
    "customer": {"title": "[お客様情報]", "evidenceIds": ["ev_customer"]},
    "dealer": {"title": "[経由先]", "evidenceIds": ["ev_dealer"]}
  },
  "evidence": {
    "ev_customer": {"page": 1, "bbox": [56.6, 164.8, 68.6, 10.5]},
    "ev_dealer": {"page": 1, "bbox": [56.6, 267.4, 52.8, 10.5]}
  },
  "fields": {
    "k_company": {"label": "貴社名(エンドユーザー殿)", "section": "customer"},
    "k_dept": {"label": "部署名", "section": "customer"},
    "e_company": {"label": "代理店/お取扱商社名", "section": "dealer"},
    "e_dept": {"label": "部署名", "section": "dealer"}
  }
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| Customer block: "お客様情報" (no brackets) | right (not checked) | right |
| Customer block: "[経由先]" | right (not checked) | wrong (other block's title) |
| Customer block: "お客様情報欄" | right (not checked) | wrong (wording differs) |
| Customer block: "顧客情報" (same meaning) | right (not checked) | wrong (wording differs) |

Titles are split into words at spaces and punctuation, so brackets do not matter. But Japanese has no spaces between words: a title with one extra character, or the same meaning in other words, is counted wrong. This also happens with paraphrases in any language; the score under-counts there.

## 5/5 · BKK contribution refund (DE): a box with no heading gets an empty title

*Source: corpus form `sha256 eb3b1283…`, page 1.*

**Form says:** "Betriebs-Kontonummer /Beitrags-Kontonummer" … "Angaben zum Arbeitnehmer" · Name · Vorname

**Marked on the page:** box with no printed heading (title ""); heading of the employee block; the employee's "Name" box.

**New spec**

```json
{
  "sections": {
    "top": {"title": "", "evidenceIds": []},
    "employee": {
      "title": "Angaben zum Arbeitnehmer",
      "evidenceIds": ["ev_employee"]
    }
  },
  "evidence": {"ev_employee": {"page": 1, "bbox": [76.3, 341.6, 135.0, 11.2]}},
  "fields": {
    "account_no": {
      "label": "Betriebs-Kontonummer /Beitrags-Kontonummer",
      "section": "top"
    },
    "n_name": {"label": "Name", "section": "employee"},
    "n_vorname": {"label": "Vorname", "section": "employee"}
  }
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| Box with no heading: "Angaben zum Arbeitgeber" | right (not checked) | right (not checked) |
| Employee block: "Angaben zum Arbeitnehmer" | right (not checked) | right |
| Employee block: "Angaben zum Arbeitgeber" | right (not checked) | wrong (wrong party) |

The account-number box has no printed heading, so the answer key writes "" and its title is not checked: a made-up title neither helps nor hurts. Before, the answer key could hold a made-up title too. The employee block's printed heading is checked like any other.
