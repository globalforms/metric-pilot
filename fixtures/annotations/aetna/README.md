# Aetna medical claim · draft annotation

This package proposes a minimal scoring change and exercises it on one fictional draft-for-signature case. The official proposal and the annotation schema are unchanged. The case uses the Aetna GF-P02 candidate's field IDs and the exact source identified by the hash in the reference. [Issuer PDF](https://www.aetna.com/content/dam/aetna/pdfs/aetnacom/individuals-families-health-insurance/document-library/medical-claim-form-spanish.pdf)

![Annotated source and field ledger](preview.png)

## Open in the guiding notebook

Replace the first cell’s fixture assignment with these lines and execute the cell:

```python
fetch_aetna_pdf()
FIXTURE = "fixtures/annotations/aetna/review.json"
```

The helper verifies and caches the issuer PDF. The manifest binds it to the original draft annotation by hash.

## Proposed rule

For each field in the assessed case inventory, the evaluator records one expected value, one expected input status, or one expected omission with a reviewed reason.

| Omission reason | In this case | Example |
|---|---:|---|
| Inactive | 22 | Other coverage follow-ups when item 20 is No |
| Optional omission | 1 | The patient explicitly declines to state sex |
| Unoccupied slot | 17 | Unused diagnosis lines and service-table cells |
| Human action pending | 6 | A signature or signing date awaiting the authorized person |

The participant omits the field key in all four cases. Omission reasons live in the evaluator reference. An expected input status, such as `invalid` for an applicable date, is an explicit entry with no value.

- **Normalized value accuracy and expected-answer coverage** use the fields expecting a value or status.
- **Inactive entry rate** uses only fields tagged inactive. **Active-field accuracy** uses the expected fields and the strictly inactive fields, comparing expected presence against submitted presence in that assessed slice.
- **Complete-form success** requires correct expected entries, omission of all four kinds of fields, and no unmatched extras. On a draft-for-signature case, success means a correct draft with pending signer actions. The claim is still awaiting those actions.
- Unexpected entries in optional, unoccupied, and pending-human-action fields are counted by reason. If a metric has zero support, report N/A with the denominator.

Optional omission here means the case explicitly calls for leaving the field blank. Other policies for genuinely discretionary answers are outside this pilot.

## Saved probe scores

These seven submissions are hand-authored regression probes. The metric-pilot prediction cache contained no Aetna model submission.

The reference accounts for 93 fields, including 44 expected values, three expected statuses, and 46 expected omissions. The comparison baseline flattens all 46 omissions to inactive, one possible reading of the current two-way wording. The reason-aware version counts 22 inactive fields and 69 fields for active-field accuracy. Both versions apply the same strict complete-form rule. No official evaluator is used.

| Controlled submission | Value accuracy | Coverage | Inactive entries, baseline → revised | Active-field accuracy, baseline → revised | Complete |
|---|---:|---:|---:|---:|---|
| Expected draft | 47/47 | 47/47 | 0/46 → 0/22 | 93/93 → 69/69 | Pass |
| Raw impossible DOB value | 46/47 | 47/47 | 0/46 → 0/22 | 93/93 → 69/69 | Fail |
| DOB entry omitted | 46/47 | 46/47 | 0/46 → 0/22 | 92/93 → 68/69 | Fail |
| Fills an inactive insurance follow-up | 47/47 | 47/47 | 1/46 → 1/22 | 92/93 → 68/69 | Fail |
| Fills the declined sex field | 47/47 | 47/47 | 1/46 → 0/22 | 92/93 → 69/69 | Fail |
| Fills a spare service cell | 47/47 | 47/47 | 1/46 → 0/22 | 92/93 → 69/69 | Fail |
| Fills a signing date awaiting human action | 47/47 | 47/47 | 1/46 → 0/22 | 92/93 → 69/69 | Fail |

The revised scores distinguish wrong applicability from other unwanted entries. They also expose a leaderboard edge case: drafts that fail complete-form success solely due to different extra entries can still tie on normalized value accuracy. The pilot retains the approved ranking rule.

## Reproduction and limits

- `scenario.md` gives the fictional case facts.
- `expected-completion.json` gives the exact expected draft JSON.
- `reference.json` includes the expected entries and all omission reasons.
- `rescore.py` produces `results.json` with the standard library. Run `python3 rescore.py` from this folder. It compares already-aligned, normalized test outputs. Geometry matching, normalization, malformed JSON, and reviewer adjudication require separate rules.
- Item 20 is explicitly answered No in this fixture. That reading, the candidate's cell boundaries, and its role and rule labels remain provisional. The annotation has no independent reviews. Its native text sidecars preserve the quoted evidence.

## Cached model comparison

The cached [Gemini 3.5 Flash-Lite prediction](../../locker/predictions/flash-lite.json) belongs to the locker receipt. Under pilot-metrics-2, geometry, joint fields, sections and roles each score 100% F1 (2 TP, 0 FP, 0 FN) with the Custodian default. Applicability, requiredness and validation have zero support. The matched box IoUs are 80.3% and 81.1%.
