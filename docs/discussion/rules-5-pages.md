# Rules: when does a question apply?

## The problem

Many questions on a form only apply in some cases: "Tier 1 Applicants Only", "If Normal Pregnancy, skip to item 25",
"Must be provided if 18 years old or above", "Only fill out if your policy is less than two years old".

Today's spec (pilot-2) has only one kind of rule: **"if one tick-box question has (or does not have) a given answer,
these questions apply (or must be answered)."** Each rule has exactly one such condition. It cannot write a rule that:

- depends on a typed answer, such as an age, a date, or whether question 1.15 was filled in;
- depends on something the form never asks, such as whether the pregnancy is normal;
- needs two conditions at once, such as being 18 or older **and** choosing the CI plan.

So a model that gets these rules right gets no credit for it.

## The solution

A rule keeps its current parts: **which questions** it is about, **what** it does to them, and **where** the form says
it. Only the condition changes. Pilot-2 wrote the condition as three separate keys; the new spec writes it as one key,
`when`, and allows three kinds of condition:

1. **A check on an answer.** For example, "tier is Tier 1", "question 1.15 was answered", or "the date of birth is at
   least 18 years before signing".
2. **A sentence the form never asks about.** For example, "the pregnancy is normal". It is written as text and points to
   where the form says it. Use this only when no question on the form can decide it.
3. **Two or more conditions joined** with **all of**, **any of**, or **not**.

A rule does one of two things:

- **required** (the usual case): if the condition is true, the question must be answered. If not, answering is optional.
- **applicable**: used only when the form says "only", "skip", "do not complete" or "except". If the condition is false,
  the question must be left blank.

The same rule written both ways:

```text
pilot-2:  { "effect": "applicable", "controller": "tier", "op": "eq", "option": "Tier 1", "sections": ["underpinning"] }
new:      { "effect": "applicable", "when": { "field": "tier", "op": "eq", "value": "Tier 1" }, "sections": ["underpinning"] }
```

The next 5 sections each show a real form page and its rule: (1) a tick box; (2) a tick box plus something the form
never asks; (3) an age limit; (4) "you filled in 1.15" plus something the form never asks; (5) a condition the form never asks at all.

## 1/5 · Boatmasters' licence (GB): section only for Tier 1 applicants

*Source: corpus form `sha256 783c01…`, page 2.*

**Form says:** "4. UNDERPINNING KNOWLEDGE – Tier 1 Applicants Only" (same heading on sections 5 and 6)

**Marked on the page:** the sentence stating the rule; what the rule switches on.

**New spec**

```json
{
  "rules": [
    {
      "effect": "applicable",
      "when": {"field": "tier", "op": "eq", "value": "Tier 1"},
      "sections": ["underpinning", "specialist", "local"],
      "evidenceIds": ["ev_tier1_s4", "ev_tier1_s5", "ev_tier1_s6"]
    }
  ],
  "evidence": {
    "ev_tier1_s4": {"page": 2, "bbox": [271.4, 220.5, 126.6, 13.4]},
    "ev_tier1_s5": {"page": 2, "bbox": [349.3, 377.8, 126.6, 13.3]},
    "ev_tier1_s6": {"page": 2, "bbox": [313.9, 748.7, 126.6, 13.4]}
  }
}
```

The simplest case: the condition is a tick box (the Tier chosen on page 1). pilot-2 can already say this with controller/op/option; here the same rule is written with `when`. 'Only' means a Tier 2 applicant leaves these sections blank, so the effect is applicable.

## 2/5 · OneAmerica physician statement (US): 'normal pregnancy' skips items 7–24

*Source: corpus form `sha256 02fd73…`, page 6.*

**Form says:** "If Normal Pregnancy, only complete 3-6 and skip to item 25" · "For All Conditions Except Normal Pregnancy, Complete The Following Items"

**Marked on the page:** Pregnancy tick box (item 1); 'normal pregnancy': never asked; the sentence stating the rule; items 7–24 (continue below the crop).

**New spec**

```json
{
  "rules": [
    {
      "effect": "applicable",
      "when": {
        "not": {
          "all": [
            {"field": "unable_cause", "op": "eq", "value": "Pregnancy"},
            {"printed": "the pregnancy is normal"}
          ]
        }
      },
      "sections": ["items_7_24"],
      "evidenceIds": ["ev_skip25", "ev_except"]
    }
  ],
  "evidence": {
    "ev_skip25": {"page": 6, "bbox": [182.8, 255.6, 245.0, 10.0]},
    "ev_except": {"page": 6, "bbox": [39.5, 300.8, 309.2, 10.0]}
  }
}
```

Two kinds of condition in one rule: a tick box the form asks (Pregnancy) and a fact it never asks (normal pregnancy). Items 7–24 apply unless both are true. pilot-2 could only write 'unless Pregnancy', which wrongly skips 7–24 for an abnormal pregnancy.

## 3/5 · Bupa VHIS proposal (HK): occupation required only from age 18 with the CI plan

*Source: corpus form `sha256 b07ee3…`, page 2.*

**Form says:** "Occupation (Must be provided if the proposed Insured Person is 18 years old or above and opts for Supplementary Critical Illness Benefit)"

**Marked on the page:** date of birth; CI plan tick boxes; the sentence stating the rule; occupation fields.

**New spec**

```json
{
  "rules": [
    {
      "effect": "required",
      "when": {
        "all": [
          {"field": "dob", "op": "ge", "value": "P18Y"},
          {"field": "ci_plan", "op": "answered"}
        ]
      },
      "fields": ["business_nature", "job_duties", "job_position"],
      "evidenceIds": ["ev_occupation_note"]
    }
  ],
  "evidence": {
    "ev_occupation_note": {"page": 2, "bbox": [26.0, 367.6, 431.0, 7.0]}
  }
}
```

A threshold on an answer: 'P18Y' on a date of birth means at least 18 years before the signing date. The occupation boxes are printed for everyone, so the effect is required (optional otherwise, never forbidden). pilot-2 cannot test a date or 'answered'.

## 4/5 · Form RS1 (GB): IAA number only if a representative is given and is an immigration adviser

*Source: corpus form `sha256 71246b…`, page 5.*

**Form says:** "1.18 If you have completed 1.15 and the address is that of your immigration adviser, state their Immigration Advice Authority (IAA) number"

**Marked on the page:** 1.15 representative's name; 'if you have completed 1.15'; 'address is that of your immigration adviser': never asked; IAA number.

**New spec**

```json
{
  "rules": [
    {
      "effect": "required",
      "when": {
        "all": [
          {"field": "rep_name", "op": "answered"},
          {
            "printed": "the representative's address is that of an immigration adviser"
          }
        ]
      },
      "fields": ["iaa_number"],
      "evidenceIds": ["ev_118"]
    }
  ],
  "evidence": {"ev_118": {"page": 5, "bbox": [40, 310, 520, 31]}}
}
```

'Have you completed 1.15' is checkable (was the name filled in?). 'Is it an immigration adviser' is never asked, so it stays as printed text. pilot-2 has neither kind of test.

## 5/5 · Pru Life critical illness claim (PH): health history only for recent policies

*Source: corpus form `sha256 eb0dfe…`, page 2.*

**Form says:** "HEALTH HISTORY (Only fill out if one of your policies is less than two years from policy effective date, date of last reinstatement, addition of rider, or increase of benefit amount.)"

**Marked on the page:** condition the form never asks (no policy dates on the form); health history section.

**New spec**

```json
{
  "rules": [
    {
      "effect": "applicable",
      "when": {
        "printed": "a policy is less than two years from its effective date, last reinstatement, rider addition or benefit increase"
      },
      "sections": ["health_history"],
      "evidenceIds": ["ev_only_fill_if"]
    }
  ],
  "evidence": {"ev_only_fill_if": {"page": 2, "bbox": [36, 83, 527, 24]}}
}
```

The whole condition is something the form never asks, so it is printed text, cited by its box. 'Only fill out if' means the section is left blank otherwise, so the effect is applicable. pilot-2 cannot write this rule at all.
