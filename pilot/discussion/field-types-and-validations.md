# Field types and document validations

**Proposed decision.** Give the predictor a versioned vocabulary of answer types. Use `integer` for a count, `number` for a measured amount and `string` for an identifier whose leading zeros matter. Record length, allowed characters and numeric bounds as separate claims with evidence. “Alphanumeric” describes allowed characters; specify an alphabet only as precisely as the form supports.

## Worked reference: “Member ID — enter six digits (0–9)”

Proposed FormSpec fragment. The current pilot spells the string field type `text`. The evidence ID below refers to the printed instruction. A label saying only “Member ID” would support neither the length nor the alphabet restriction.

```json
{
  "fields": {"member_id": {"type": "string"}},
  "validations": [
    {"kind": "length", "fields": ["member_id"], "min": 6, "max": 6,
     "evidenceIds": ["id_instruction"]},
    {"kind": "character_set", "fields": ["member_id"],
     "alphabet": "ascii_digits", "evidenceIds": ["id_instruction"]}
  ]
}
```

## Track A · Recover the field and its constraints

Assume one aligned field, with its type, label and grounding correct. The type diagnostic and joint-field F1 are both 100% in each row. The current validation diagnostic counts three claims: lower bound, upper bound and alphabet.

| Validations recovered | TP / FP / FN | Validation F1 |
|---|---:|---:|
| Both bounds and the digit alphabet | 3 / 0 / 0 | 100% |
| Both bounds only | 2 / 0 / 1 | 80% |
| None | 0 / 0 / 3 | 0% |

## Track B · Complete the same field from the scenario

One applicable field, no extras. Assume the ID is required for submission. Answer accuracy and case pass are current pilot outcomes. Readiness is the proposed separate check for a valid required value.

| Scenario input | Submitted member ID | Accuracy / case | Proposed readiness |
|---|---|---|---|
| `"001234"` | `{"value":"001234"}` | 1/1 · pass | Ready |
| `"001234"` | `{"value":"1234"}` | 0/1 · fail | Too short |
| `"001234"` | Key omitted | 0/1 · fail | Required ID absent |
| No ID supplied | Key omitted | 1/1 · pass | Required ID absent |

In the last row the evaluator expects `{"status":"missing"}`. Omitting the key faithfully reflects the scenario. The same blank loses credit when the scenario supplies an ID.

**Decision for coauthors.** Adopt the standard base types, retain evidence-linked validation claims, and report faithful completion alongside submission readiness. See [the completeness proposal](https://github.com/globalforms/metric-pilot/issues/7).
