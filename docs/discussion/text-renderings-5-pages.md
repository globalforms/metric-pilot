# Text with several correct spellings

## The problem

The same answer can be written in several correct ways: an address with or without commas, "Kenya" for "Kenyan",
"Spouse" for "Wife". Today the answer must match the answer key exactly, so these count wrong.

≈52% of forms have a name or address box; ≈12% ask for a nationality, country or relationship.

## The solution

**An LLM judge decides** when the answer does not match the answer key exactly. It gets the field's label, the
answer key and the model's answer, and says *same* or *different*. Same means the same fact, just as precise,
in the order the form asks for. The judge is fixed (same model, prompt, temperature 0), so scores do not drift.

| Answer key → the model writes | Today | New |
| --- | --- | --- |
| "Alex Smith, 1234 Oak Street" → "Alex Smith 1234 Oak Street" | wrong | right (judge: same) |
| "Kenyan" → "Kenya" | wrong | right (judge: same) |
| "Wife" → "Relative" | wrong | wrong (judge: less precise) |
| "… V6P 3E2" → "… V6P 3E3" | wrong | wrong (judge: different) |

## 1/5 · Langara College enrolment letter (Canada): name and full address in one box

*Source: corpus form `sha256 15954a64…`, page 1.*

**Form says:** "Mail to (include Name and Full Address):"

**Marked on the page:** one box: name, street, city, province, postal code; its caption; the same name asked in parts above.

**New spec**

```json
{
  "expected": {
    "mail_to": {"value": "Alex Smith, 1234 Oak Street, Vancouver, BC V6P 3E2"}
  }
}
```

| The model writes | Today | New |
| --- | --- | --- |
| Alex Smith / 1234 Oak Street / Vancouver BC V6P 3E2  (3 lines) | wrong | right (judge: same) |
| Alex Smith, 1234 Oak St., Vancouver, BC V6P 3E2 | wrong | right (judge: same) |
| … Vancouver, BC V6P 3E3 | wrong | wrong (judge: different) |

Three lines instead of commas, or 'St.' for 'Street', is the same address. A postal code one character off is a different address.

## 2/5 · Good Faith Sacco membership (Kenya): nationality and sex written in words

*Source: corpus form `sha256 e2b9396b…`, page 1.*

**Form says:** "Sex: …  Nationality: …  Marital Status: …" · "Email address …"

**Marked on the page:** Sex and Nationality blanks; Email blank.

**New spec**

```json
{
  "expected": {
    "nationality": {"value": "Kenyan"},
    "sex": {"value": "Female"},
    "email": {"value": "wanjiru.akinyi@gmail.com"}
  }
}
```

| The model writes | Today | New |
| --- | --- | --- |
| Nationality: Kenya | wrong | right (judge: same) |
| Sex: F | wrong | right (judge: same) |
| Nationality: Tanzanian | wrong | wrong (judge: different) |
| Email: wanjiru_akinyi@gmail.com | wrong | wrong (judge: different) |

'Kenya' and 'F' say the same thing as 'Kenyan' and 'Female'. Another country, or an email with '_' instead of '.', is a different answer.

## 3/5 · CVS Specialty enrolment (US): the form prints the name order

*Source: corpus form `sha256 a32e9728…`, page 1.*

**Form says:** "Parent/Caregiver/Legal Guardian Name (Last, First): ___ Relationship to patient: ___"

**Marked on the page:** caregiver's name; printed order (Last, First); relationship.

**New spec**

```json
{
  "expected": {
    "guardian_name": {"value": "Smith, Daniel"},
    "guardian_relationship": {"value": "Husband"}
  }
}
```

| The model writes | Today | New |
| --- | --- | --- |
| Name: Smith Daniel | wrong | right (judge: same) |
| Name: Daniel Smith | wrong | wrong (judge: wrong order) |
| Relationship: Spouse | wrong | right (judge: same) |
| Relationship: Relative | wrong | wrong (judge: less precise) |

The form asks for 'Last, First', so the judge also checks the order. 'Spouse' means 'Husband'; 'Relative' is less precise.

## 4/5 · Evangelische Verwaltungsgemeinschaft (Germany): an address cell in a table of people

*Source: corpus form `sha256 c4fafce1…`, page 1.*

**Form says:** "Name · Vorname · Geb.Datum · Anschrift · Unterschrift*"

**Marked on the page:** Anschrift (address), first person; Vorname (given names), first person.

**New spec**

```json
{
  "expected": {
    "anschrift_1": {"value": "Hauptstraße 12, 90403 Nürnberg"},
    "vorname_1": {"value": "Anna Maria"}
  }
}
```

| The model writes | Today | New |
| --- | --- | --- |
| Anschrift: Hauptstr. 12, 90403 Nürnberg | wrong | right (judge: same) |
| Anschrift: Hauptstrasse 12 90403 Nürnberg | wrong | right (judge: same) |
| Anschrift: Hauptstraße 21, 90403 Nürnberg | wrong | wrong (judge: different) |
| Vorname: Maria Anna | wrong | wrong (judge: different) |

'Hauptstr.' and 'ss' for 'ß' are the same street. A different house number, or the given names swapped, is a different answer.

## 5/5 · Japan Pension disability benefit (Japan): name and address in Japanese

*Source: corpus form `sha256 0bd945c4…`, page 1.*

**Form says:** "受給権者 住所 … 氏名" · "配偶者および子の氏名 · 受給権者との続柄"

**Marked on the page:** claimant's address (住所) and name (氏名); relationship (続柄), first row.

**New spec**

```json
{
  "expected": {
    "claimant_name": {"value": "山田 太郎"},
    "claimant_address": {"value": "北海道札幌市中央区北1条西2丁目1番地"},
    "spouse_relationship": {"value": "妻"}
  }
}
```

| The model writes | Today | New |
| --- | --- | --- |
| 氏名: 山田太郎  (no space) | wrong | right (judge: same) |
| 住所: …北１条西２丁目１番地  (full-width digits) | wrong | right (judge: same) |
| 続柄: 配偶者  (spouse) | wrong | right (judge: same) |
| 続柄: 家族  (family) | wrong | wrong (judge: less precise) |

A name without the space, full-width digits and 配偶者 (spouse) for 妻 (wife) are the same answer. 家族 (family) is less precise.
