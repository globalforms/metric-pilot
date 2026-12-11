# Signature and stamp requirements

This synthetic observation applies the [FormSpec change process](../../CONTRIBUTE.MD#proposing-a-formspec-change). It adapts Yiming’s design question in [PR #18](https://github.com/globalforms/metric-pilot/pull/18). It proposes no schema or scoring change for this PR.

## Observation

| Synthetic instruction | Question to resolve |
| --- | --- |
| Sign here. | Does a signature-only region need to be distinguishable from a free-text field in Track A? |
| Sign or apply the organization stamp. | Can Track B accept either mark when the scenario supports both? |
| Sign and apply the organization stamp. | Does a single mark earn partial credit, or does it only affect readiness? |
| Sign on the left and stamp on the right. | How should the reference distinguish two separately grounded regions from a combined target? |

A form's permitted marks and the scenario's evidence are independent inputs. If a form accepts either mark but the scenario states that only a stamp was applied, a signature claim is unsupported. If the scenario mentions no mark, an omission can faithfully reflect the scenario while the application still awaits a human action.

## Current pilot and proposed investigation

The current producer contract has no dedicated mark field. A text field can retain the region and label, but it does not express which marks satisfy the source instruction. Track B compares entry statuses exactly. Adding more status values would still require an explicit policy for alternatives, pairs, missing evidence, and separate regions.

Compare two options: a dedicated field type when the writable target is a mark, or a constraint on an existing field representation when the region already expresses the needed layout. A synthetic regression should distinguish signature-only, stamp-only, either, both, and absent evidence. Before adoption, record how real pilot forms express those distinctions, including bilingual conjunctions and captions that leave the intended actor or mark ambiguous. That corpus review is pending.

Check implications for the existing incident and locker fixtures and the Aetna draft before changing references. Preserve established historical outcomes and introduce versioned examples if the contract or scoring changes. Any Aetna reannotation requires independent review.
