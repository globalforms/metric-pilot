# Signature or stamp: a box that asks for a mark, not for text

## The problem

Across East Asia a form often asks for a mark rather than for text, and prints which marks it will accept:
"負責人：（簽名或蓋章）", "发票申请人盖章或签字", "主診醫生簽署及蓋章". A signature, a seal, or both can be
the correct answer, and the page prints which.

Today's spec (pilot-2) builds `fields` from a discriminated union of `EntryField | ChoiceField`, keyed on `type`,
whose values are `text`, `date` and `choice`. There is no branch for a mark, so a signature box is declared
`text`. Three consequences follow.

**A model cannot say what it understood.** The discriminator has no case for it, so the spec is rejected:

```text
PredictionFormSpec.model_validate_json(...)  ->  1 validation error for fields.principal_mark
```

**Two candidates score the same.** One reads the printed "（簽名或蓋章）" and records that a stamp is accepted;
the other takes the box for a place to type a name. Both must emit `"type": "text"`, so nothing separates them:

| Candidate | Joint fields | Field type | Geometry |
|---|---:|---:|---:|
| Recorded that a stamp is accepted | 100% | 100% | 100% |
| Treated it as a box to type a name | 100% | 100% | 100% |

**Track B rewards the wrong completion.** The scenario places a signature in the mark box. The expected answer
must be a string, so the only answer that scores is the typed name:

| Submitted for the mark box | Answer accuracy | Case |
|---|---:|---|
| `{"value": "陳大文"}` typed as text | 2/2 | pass |
| `{"value": "公司印鑑"}`, reporting a stamp | 1/2 | fail |

This is also the clearest case for the AcroForm-only baseline. A reader that takes the widget at face value sees
a text field and records a mark box as a place to type a name.

The format appears on 149 of the 886 blank Chinese forms (17%): Hong Kong 54, Taiwan 53, Mainland 38, Macau 4.
A further 87 ask for a signature **and** a stamp in the same box: Hong Kong 56, Mainland 19, Macau 7, Taiwan 5.
Japanese forms use the same pattern with more kinds of mark, and deserve a brief of their own.

## The solution

Add a third branch to the union that `fields` already discriminates on, the way `validations` already
discriminates on `kind`. The branch carries no new keys; the accepted marks are the `type` value itself.

```python
class MarkField(FieldSpec):
    type: Literal["signature", "stamp", "signature_or_stamp", "signature_and_stamp"]
    options: Annotated[dict[str, str], Field(max_length=0)]
```

The published schema then offers the model four more cases on the same discriminator it already follows:

```text
discriminator.mapping: choice, date, signature, signature_and_stamp, signature_or_stamp, stamp, text
```

| Printed on the form | `type` |
|---|---|
| 簽名或蓋章 · 盖章或签字 · Signature and/or Chop | `signature_or_stamp` |
| 簽署及蓋章 · 簽名及蓋章 | `signature_and_stamp` |
| A box that accepts only a seal | `stamp` |
| A box that accepts only a handwritten signature | `signature` |

**Track A needs no change.** The field check already compares `type`, so the new values are scored the moment the
reference can carry them. With the scorer untouched and the reference declaring `signature_or_stamp`:

| Candidate | Joint fields | Field type | Geometry |
|---|---:|---:|---:|
| Recovered `signature_or_stamp` | 100% | 100% | 100% |
| Recovered `text` | 50% | 50% | 100% |

The box is still found either way, so geometry holds at 100% and only the field and its type fall. That is the
separation the current spec cannot produce.

**Track B needs one line.** A completion reports which mark was placed by reusing the entry status, whose
vocabulary grows from `missing | conflicting | invalid` to include `signed`, `stamped` and `signed_and_stamped`:

```json
{"principal_mark": {"status": "stamped"}}
```

A status is admitted by the printed caption: `signature_or_stamp` by `signed`, `stamped` or `signed_and_stamped`,
`signature_and_stamp` only by `signed_and_stamped`, and each single-mark type only by its own. Where the caption
admits either mark and the scenario does not settle which, more than one answer is correct; this is the same
question raised in [text renderings](text-renderings-5-pages.md).

The next 5 sections each show a real form page: (1) either one; (2) the same rule in simplified Chinese, stamp
first; (3) both marks in one box; (4) one field with a caption in two languages; (5) a printed caption that is
not a validation.

## 1/5 · Corporate credit application (TW): either one

*Source: corpus form `sha256 1783a956…`, page 1.*

**Form says:** `負 責 人：                          (簽名或蓋章)`

**Marked on the page:** the caption 負責人; the bracketed instruction; one box.

One box, one mark, either kind. The bracket is the whole rule, and it sits beside the box rather than in the
question. Carrying it in the label preserves the words; only `type` makes it scoreable.

**New spec**

```json
{
  "fields": {
    "principal_mark": {
      "type": "signature_or_stamp",
      "label": "負責人 (簽名或蓋章)",
      "evidenceIds": ["e_principal"],
      "regions": ["r_principal"]
    }
  }
}
```

## 2/5 · Manual invoice request (CN): the same rule, stamp first

*Source: corpus form `sha256 201e520e…`, page 1.*

**Form says:** `发票申请人盖章或签字`

**Marked on the page:** the caption; the ruled line that follows it.

Simplified Chinese, and the order is reversed: the stamp is named first. The recorded value is the same as 1/5,
which is the point. Printed order and script do not change which marks the box admits, and the annotation
guidance should say so, in case an annotator records the reversal as a different rule.

**New spec**

```json
{
  "fields": {
    "applicant_mark": {
      "type": "signature_or_stamp",
      "label": "发票申请人盖章或签字",
      "evidenceIds": ["e_applicant"],
      "regions": ["r_applicant"]
    }
  }
}
```

## 3/5 · Medical claim, physician section (HK): both marks in one box

*Source: corpus form `sha256 11184775…`, page 3.*

**Form says:** `主診醫生/外科醫生/專科醫生簽署及蓋章` beside `Signature and chop of attending
Physician/Surgeon/Specialist`

**Marked on the page:** both halves of the caption; the box; the adjacent 日期 (date) box.

及 (and) admits only the pair, so the type is `signature_and_stamp` and a single mark does not satisfy it. The
caption also names the actor, which the field records as its `role`; the [roles](role-evaluation.md) brief should
decide whether "attending Physician/Surgeon/Specialist" is one role or three.

**New spec**

```json
{
  "fields": {
    "physician_mark": {
      "type": "signature_and_stamp",
      "label": "主診醫生/外科醫生/專科醫生簽署及蓋章",
      "role": "Attending physician",
      "evidenceIds": ["e_physician"],
      "regions": ["r_physician"]
    }
  }
}
```

## 4/5 · Policy service request (MO): one field, two captions

*Source: corpus form `sha256 3aa73855…`, page 2.*

**Form says:** `簽署或公司印鑑` beside `Signature and/or Company Chop`

**Marked on the page:** both halves of the bilingual caption; one box.

One box, one field, and the caption printed twice. Both halves anchor the same field, so `evidenceIds` carries
two IDs and the label records both, following [annotation and prompt guidance](annotation-and-prompt-guidance.md).
Neither half changes the type: the admitted marks are the two the caption names.

**New spec**

```json
{
  "fields": {
    "policyholder_mark": {
      "type": "signature_or_stamp",
      "label": "簽署或公司印鑑 Signature and/or Company Chop",
      "evidenceIds": ["e_caption_zh", "e_caption_en"],
      "regions": ["r_policyholder"]
    }
  }
}
```

## 5/5 · Securities settlement instruction (HK): a caption that is not a validation

*Source: corpus form `sha256 0985fd83…`, page 2.*

**Form says:** `請用留存本行之印鑑簽署` beside `Please use signature(s)/chop(s) filed with the Bank`

**Marked on the page:** both halves of the caption; the signing box.

The caption admits both kinds of mark, which fixes the type. The rest of it places no condition on the submitted
value, so it stays in `evidenceIds` and `validations` stays empty: `validations` carries unary constraints on a
supplied value, and nothing here is one. A `tool_call` under the
[validation strategy](validation-strategy.md) would not change that.

The caption also prints a plural, `signature(s)/chop(s)`: one box, more than one mark. How many marks one field
holds is the counting question [repeats](repeats-5-pages.md) raises.

**New spec**

```json
{
  "fields": {
    "authorised_mark": {
      "type": "signature_or_stamp",
      "label": "請用留存本行之印鑑簽署 Please use signature(s)/chop(s) filed with the Bank",
      "evidenceIds": ["e_specimen_note"],
      "regions": ["r_authorised"]
    }
  },
  "validations": []
}
```

## Decision for coauthors

1. Add `MarkField` to the `fields` union, discriminated on `type` as `EntryField` and `ChoiceField` already are.
2. Extend the Track B entry status with `signed`, `stamped` and `signed_and_stamped`.

One related note for the roles brief: Taiwanese forms often print 簽章, a single word covering both marks, twice
on one line under different labels, for example `委託人簽章：   受託人簽章：` (corpus form `sha256 0593fa89…`,
page 1). The admitted marks are the same for both; only the `role` differs.
