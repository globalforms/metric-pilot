# Track A matching for shifted answer boxes

**Proposal for coauthor review.** A model can identify the right field while shifting its answer box enough to miss the overlap threshold. The evaluation should be able to recognize that correspondence and still count the localization error.

## Current pilot behavior

The [current matcher](../../src/globalforms/metrics/alignment.py) admits same-page box pairs whose intersection covers at least 50% of the reference box and 20% of the prediction. It maximizes the number of one-to-one region matches. A field pair requires the same nonempty set of owned regions after alignment. The [Track A scorer](../../src/globalforms/metrics/track_a.py) then evaluates type, normalized label, option ownership, and cardinality for joint-field credit. Field IDs may differ across specs.

## Proposed two-pass assignment

Use the original, unrotated PDF coordinate space. Partition answer regions by page and solve one-to-one assignments independently per page. Retain all eligible candidates for the assignment so it can resolve competing predictions.

1. **Overlap pass.** Admit pairs that pass the existing overlap thresholds. Maximize the number of matched pairs, then maximize total IoU among assignments with that cardinality. Use center distance as a final geometric tie-break, with stable IDs for reproducible ordering. Lock the resulting pairs before the fallback.
2. **Shift fallback.** On each page, consider only boxes left unmatched by the overlap pass. Allow zero intersection when the center offset is within a calibrated, size-aware tolerance in PDF points with an absolute cap. Check box dimensions for plausibility and favor smaller center offsets. Where plausible candidates are geometrically close, compare their owning fields' printed labels using normalized Levenshtein distance after case folding and whitespace normalization. Use labels for disambiguation when both are available. A shared label alone cannot admit a distant pair.
3. **Abstention.** Allow both sides to remain unmatched. Require a clear preference before accepting a fallback pair. Where the best feasible assignments are effectively tied, leave disputed pairs unmatched. Stable ID ordering is for reproducibility and should never settle an ambiguous fallback.

For fields with multiple answer regions, retain the requirement that the paired regions recover the full set of owned regions. A partial region match remains visible in the review but does not establish a field pair.

## Scoring and review

- **Geometry** continues to award true positives only for first-pass pairs that satisfy the current overlap thresholds. A fallback pair that misses those thresholds still contributes a false positive and a false negative.
- **Field correspondence** can use accepted pairs from either pass. Apply the existing exact label check after normalization, as well as type, option ownership, and cardinality. Text similarity affects pairing only.
- **Review output** should identify the pass for each pair and show IDs, page, raw IoU, center offset in PDF points, and the remaining unmatched regions. Mark fallback correspondences explicitly so a reader can trace field credit and geometry errors to the same pair.

For example, consider a shifted `Pickup date` box close to its reference on the Locker form. If it misses overlap but is the only convincing nearby candidate, the fallback can recover the field correspondence. The report still shows its low or zero IoU and the geometry error.

## Calibration decisions

Start with synthetic shifts of several magnitudes and directions on Locker. Add dense rows, repeated labels, box-size mismatches, two predictions competing for one reference, and identical-looking boxes on different pages. Confirm that obvious existing matches remain stable and inspect whether the fallback recovers the intended field or incorrectly claims its neighbor. Include a systematic page shift as a stress case and keep coordinates unchanged during scoring.

Use independently reviewed cases to choose the center tolerance, absolute cap, dimension checks, and ambiguity margin. Report recovery and wrong-pair counts separately, alongside abstentions. Review the impact on downstream section, role, and rule scores before adopting the policy. Track B policy and any change to the published scorer version are separate decisions.
