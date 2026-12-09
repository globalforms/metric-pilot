# Validations as tools in GlobalForms

Proposal for coauthor discussion · 19 November 2026

We propose recording a document-specific validation as a deferred function call. Track A asks whether a system recovers the call from a blank form. Track B asks whether it handles a supplied value correctly.

## What would change in the spec

**Current pilot.** Each entry in `FormSpec.validations` has a fixed kind and kind-specific parameters. This is how the local pilot expresses an instruction that the reference number must leave remainder 1 when divided by 97.

```json
{"kind": "checksum", "algorithm": "decimal_mod_97", "remainder": 1,
 "fields": ["reference_number"], "evidenceIds": ["checksum_instruction"]}
```

**Proposed extension.** Add a `tool_call` kind alongside the existing kinds. A versioned tool catalog defines the function signature once. In this example it is `decimal_remainder(value: str, modulus: int, expected: int) → bool`. The form spec would store the following call.

```json
{"validations": [{
  "kind": "tool_call", "tool": "decimal_remainder", "version": 1,
  "inputs": {"value": {"fieldId": "reference_number"}},
  "arguments": {"modulus": 97, "expected": 1},
  "evidenceIds": ["checksum_instruction"]
}]}
```

Here `reference_number` identifies an existing field. The evidence ID points to the printed instruction. At completion time the runner passes the original digit string to the function and compares its decimal remainder with the expected value.

## What each track scores

**Track A · Rule recovery.** Compare the aligned field, function and arguments with the reviewed rule. Only score constraints supported by the form. “Pickup date” establishes the field type. A printed “YYYY-MM-DD” also establishes a format. Six character cells support a maximum of six. “Exactly six digits” also supplies a minimum and a digit alphabet.

**Track B · Completion behavior.** Award the paired check when the system handles both supplied values correctly. Include the missing-value case to verify omission separately.

| Scenario supplies | Expected completion |
| --- | --- |
| `00098` | Return `00098`, preserving its leading zeroes. |
| `00099` | Return `invalid`. Its remainder is 2. |
| No reference number | Accept omission. There is no supplied value to validate. |

Run the same scenarios with the reviewed spec and with the recovered spec. Compare their results to locate recovery errors. Keep the execution trace for diagnosis.

## Shared callable format and execution checks

If FormSpec keeps fixed validation shapes alongside callable validators, `kind: "tool_call"` tells the evaluator how to read the entry. If all validators use the callable format, the `validations` array already gives the entry its meaning. Each entry can carry a function reference, named arguments bound to fields or constants, and source evidence. The function reference tells the runner where to resolve it, either in the versioned catalog or in the submitted implementation.

Keep an organizer-authored suite alongside each reviewed validation. Each case supplies values keyed by field ID and an expected result. The evaluator resolves the submitted field bindings and calls the function in an isolated worker with no network and resource limits. Record a correct return, incorrect return, or execution failure for each case. An exception, timeout, or invalid return type counts as an execution failure. Publish representative examples and hold out additional reviewed cases. Score the rule's field bindings and source evidence alongside behavior on those cases.

| Validation | Example inputs | Expected return |
| --- | --- | --- |
| Decimal remainder is 1 modulo 97 | `reference_number = "00098"` | `true` |
| Decimal remainder is 1 modulo 97 | `reference_number = "00099"` | `false` |
| Decimal remainder is 1 modulo 97 | `reference_number = "00195"` | `true` |
| Aetna patient date of birth | `patient_birth_date = "02/29/2020"` | `true` |
| Aetna patient date of birth | `patient_birth_date = "02/29/2021"` | `false` |
| Aetna patient date of birth | `patient_birth_date = "2020-02-29"` | `false` |

Item 11 of the [Aetna claim form](https://www.aetna.com/content/dam/aetna/pdfs/aetnacom/individuals-families-health-insurance/document-library/medical-claim-form-spanish.pdf#page=2) prints `MM/DD/AAAA`. The dates above are synthetic. Test the date as rendered for the form, checking both format and calendar validity. Test preservation of leading zeroes and omission of optional inputs at the completion level.

The same argument format supports more than one field. Item 35 of the Aetna form supplies admission and discharge date fields. As an illustrative cross-field check, bind `admission` and `discharge` to those two fields and test the predicate `admission <= discharge` on parsed dates.

| Admission | Discharge | Expected return |
| --- | --- | --- |
| 2020-02-28 | 2020-02-29 | `true` |
| 2020-02-29 | 2020-02-29 | `true` |
| 2020-02-29 | 2020-02-28 | `false` |

The form labels the two dates. Their ordering is an inferred domain rule and would need reviewer approval before inclusion in scored ground truth.

## Decision for the pilot

The model would receive the catalog of signatures and allowed arguments. For an unfamiliar rule, let it propose a signature, implementation and source evidence. Withhold the checksum tool as a first experiment. Freeze the proposed function before running it in isolation on independently authored, hidden cases. Compare it with the registered-tool baseline.
