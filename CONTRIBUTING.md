# Contributing to GlobalForms

Clone `https://github.com/globalforms/metric-pilot.git` and follow the [fixture quickstart](README.md#quickstart) from the repository root. Start a branch from current `main` for your change. If you have this repository as a Form2Agent submodule, check its branch and local status first. A parent checkout may pin an older revision.

## Choose a workflow

| Work | Start here |
| --- | --- |
| FormSpec and Track A | Read [the typed model](src/globalforms/spec.py), compare an incident prediction with its reference in the [notebook](GlobalForms-metric-pilot.ipynb), and check the matching and component counts in [the scorer](src/globalforms/metrics/track_a.py). |
| Track B and submission semantics | Read the [incident review manifest](fixtures/incident/review.json) alongside its scenarios, expectations, and submissions. Check both oracle and recovered-spec cases before changing grading behavior. |
| Annotation and translation | Use the [notebook review workflow](README.md#run-the-notebook) and [fixture manifest guide](README.md#1-supply-a-bundle). The standalone annotation UI and translation harness are planned integration work. |
| Prediction and participant starters | Use a bundled prediction to test the FormSpec boundary locally. Follow [PR #13](https://github.com/globalforms/metric-pilot/pull/13) for the provider and starter proposals and [PR #5](https://github.com/globalforms/metric-pilot/pull/5) for the teaching notebook. |
| Metric and annotation proposals | Start with the [discussion index](docs/discussion/README.md). Link the relevant issue or draft PR and show the proposed behavior on a small fixture. |

For the status of local prototypes and the open draft PRs, see the [migration inventory](docs/migration-inventory.md).

## Check a change

Run the fast fixture check from the README first. Then run the suite below. PDF-backed checks use Poppler's `pdfinfo` and `pdftoppm` on PATH. Use the README's notebook instructions for changes to figures or the review workflow.

```sh
uv run --locked python -m unittest discover -s tests -v
git diff --check
```

In your PR, link the motivating issue, describe which fixtures and tracks you exercised, and report checks and limitations. For scoring changes, show the fixture counts before and after the change. Keep schema and metric versions explicit and preserve historical regression expectations with their original version.

## Handle fixtures and annotations

Use synthetic examples or material cleared for public use. Keep private PDFs, page images, unreleased references, hidden test answers, credentials, and raw provider outputs out of this public repository. Preserve stable IDs, source hashes and coordinate conventions when extending a bundle. Label model output as a candidate and record human review separately. Include the document evidence and scenario text that support any new expected answer. Keep local reports in ignored `output/`.
