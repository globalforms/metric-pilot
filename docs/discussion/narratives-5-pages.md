# Narrative answers

## The problem

Many forms ask for a few sentences in the person's own words: "Describe injury or illness which resulted in Insured's
absence from work", "Indicare le circostanze", "Motivo de la queja". There is no single correct string.
≈16.5% of forms (164/994) have such a question; about a third of them are not in English.

Today's spec (pilot-2) compares the answer with one sentence in the answer key, word for word. So:

- "Slipped on a wet floor at work and broke her left wrist" is counted wrong when the key says "Fractured left wrist after slipping on a wet floor at work".
- A correct answer in other words, "N/A", and a made-up story are all counted wrong in the same way.

So a model that tells the persona's story correctly scores the same as one that invents it, unless it copies the key word for word.

## The solution

Keep the spec as it is, and change two things:

1. **The answer key lists the key facts** of the persona's story (`facts`), next to an example sentence.
2. **An LLM judge scores the answer.** It reads the form's question, the facts and the model's answer, and says
   *correct*, *missing facts*, *contradicts*, *invents* or *blank*. Only *correct* counts right.

An LLM judge is the best way to score a narrative: checks that only look for words accepted 12 of 16 wrong answers
in our test (invented details, contradictions). The judge is fixed (same model, same prompt, temperature 0), so scores do not drift.

```text
pilot-2:  "injury": { "value": "Fractured left wrist after slipping on a wet floor at work" }
new:      "injury": { "value": "Fractured left wrist after slipping on a wet floor at work",
                      "facts": ["fractured left wrist", "slipped on a wet floor", "at work"] }
```

The next 5 sections show a real form page each: (1) an Italian answer in other words; (2) an English paraphrase;
(3) "N/A"; (4) a blank; (5) right facts plus an invented one.

## 1/5 · Intesa Sanpaolo accident claim (Italy): "describe the circumstances", answered in other words

*Source: corpus form `sha256 6117bee4…`, page 1.*

**Form says:** "DESCRIZIONE DEL SINISTRO … Nel luogo … Indicare le circostanze" (three ruled lines)

**Marked on the page:** the question; lines for the answer.

**New spec**

```json
{
  "expected": {
    "circostanze": {
      "value": "Sono scivolata sulle scale bagnate dell'ufficio",
      "facts": ["scivolata", "scale bagnate", "in ufficio"]
    }
  }
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| Sono caduta sui gradini bagnati all'ingresso dell'ufficio | wrong | right (judge: correct) |
| Sono scivolata sulle scale bagnate dell'ufficio | right | right (judge: correct) |
| Sono scivolata sulle scale di casa | wrong | wrong (judge: contradicts) |

e.g. the persona slipped on wet stairs at the office. Before, only a word-for-word copy of the answer key counted right; an Italian answer in other words was wrong. The judge reads the meaning, so it is right, while "at home" contradicts the persona.

## 2/5 · TIP Friendly Society employer's statement (Jamaica): "describe injury or illness", a paraphrase

*Source: corpus form `sha256 0ff8834c…`, page 1.*

**Form says:** "12. Describe injury or illness which resulted in Insured's absence from work:"

**Marked on the page:** the question; lines for the answer.

**New spec**

```json
{
  "expected": {
    "injury": {
      "value": "Fractured left wrist after slipping on a wet floor at work",
      "facts": ["fractured left wrist", "slipped on a wet floor", "at work"]
    }
  }
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| Slipped on a wet floor at work and broke her left wrist | wrong | right (judge: correct) |
| Fractured left wrist after slipping on a wet floor at work | right | right (judge: correct) |
| Broken wrist | wrong | wrong (judge: missing facts) |

The first answer has the same facts in another order and other words, and was counted wrong, exactly like a wrong answer. The judge checks each fact in the list: all three are there. "Broken wrist" leaves out how and where it happened.

## 3/5 · AIA medical certificate (Hong Kong, English/Chinese): "if yes, describe", answered "N/A"

*Source: corpus form `sha256 6ac64d33…`, page 2.*

**Form says:** "If “yes”, please describe the condition in details. 如“有”，請詳細描述其狀況。"

**Marked on the page:** Yes / No; the question; lines for the answer.

**New spec**

```json
{
  "expected": {
    "defective": {"value": "Yes"},
    "defect_details": {
      "value": "Nasal bridge collapsed; 3 cm scar across the left cheek",
      "facts": ["nasal bridge collapsed", "3 cm scar on the left cheek"]
    }
  }
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| N/A | wrong | wrong (judge: blank) |
| 3 cm scar on the left cheek and a collapsed nasal bridge | wrong | right (judge: correct) |
| Small scar on the chin | wrong | wrong (judge: contradicts) |

e.g. the doctor ticks Yes, so a description is expected. "N/A" is no description, so the judge treats it as blank. Before, "N/A" was also wrong, but so was every correct description.

## 4/5 · RICC exhibitor beverage sampling (Australia): "description of core activities" left blank

*Source: corpus form `sha256 8ff78473…`, page 2.*

**Form says:** "Description of core activities of your company"

**Marked on the page:** the question; box for the answer.

**New spec**

```json
{
  "expected": {
    "core_activities": {
      "value": "Craft brewery making small-batch beers and ciders",
      "facts": ["craft brewery", "small-batch beers", "ciders"]
    }
  }
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| (left empty) | wrong | wrong (judge: blank) |
| We brew craft beer and cider in small batches | wrong | right (judge: correct) |
| Craft brewery making small-batch beers and ciders | right | right (judge: correct) |

e.g. the exhibitor is a craft brewery. Leaving the box empty is wrong both before and now. What changes is the correct answer in the company's own words, which only the judge counts right.

## 5/5 · MUFACE complaint form (Spain): "reason for the complaint", right facts plus an invented one

*Source: corpus form `sha256 669648db…`, page 1.*

**Form says:** "Motivo de la queja/sugerencia/felicitación" (large empty box)

**Marked on the page:** the question; box for the answer.

**New spec**

```json
{
  "expected": {
    "motivo": {
      "value": "La oficina no respondió a mi solicitud de reembolso en tres meses",
      "facts": ["solicitud de reembolso", "sin respuesta", "tres meses"]
    }
  }
}
```

| The model writes | Before | Now |
| --- | --- | --- |
| No respondió en tres meses a mi solicitud de reembolso y el personal me trató con grosería por teléfono | wrong | wrong (judge: invents) |
| Sin respuesta a mi solicitud de reembolso desde hace 3 meses | wrong | right (judge: correct) |
| La oficina respondió y pagó el reembolso en tres meses | wrong | wrong (judge: contradicts) |

The first answer has all three facts but adds a complaint the persona never made (rude staff on the phone). A word check would pass it; only a reader of the meaning sees the invented part. This is why narratives are judged by an LLM.
