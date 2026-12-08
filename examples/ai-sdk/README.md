# Track A and Track B starters with the Vercel AI SDK

From the metric-pilot root, run `uv sync --locked`, then activate the environment with `source .venv/bin/activate`. In this directory run `npm ci` and `npm test` (tested with Node 24). The test uses a mock model and the locker PDF. Set `PYTHON` to choose another interpreter with the local metric-pilot package installed.

Run `python contract.py --help` from this directory to list the Python bridge commands. Use `python contract.py COMMAND --help` to see what each command reads and writes.

## Try Track A offline

After running `npm test`, score the saved locker prediction from this directory:

```sh
python score.py ../../fixtures/locker/predictions/flash-lite.json ../../fixtures/locker/review.json
```

The scorer reads the reference and default role from the manifest. The archived locker prediction earns 100% geometry and joint-field F1. N/A denotes zero support.

## Generate a submission

With Vercel AI Gateway credentials and a PDF-capable model ID in `MODEL_ID`, the following commands generate a bare FormSpec JSON file and score it. A cache miss makes a live provider request that can incur charges.

```sh
mkdir -p ../../output/track-a
node run.mjs "$MODEL_ID" ../../fixtures/locker/locker.pdf ../../output/track-a/cache > ../../output/track-a/locker.json
python score.py ../../output/track-a/locker.json ../../fixtures/locker/review.json
```

Pass a configured AI SDK model from your application. For example, install `@ai-sdk/google` in the calling application, configure its credentials and use:

```js
import { google } from "@ai-sdk/google";
import { readFile } from "node:fs/promises";
import { predictFormSpec } from "./predict.mjs";

const spec = await predictFormSpec({
  model: google(process.env.MODEL_ID),
  pdf: await readFile(process.env.FORM_PDF),
  cacheDir: process.env.PREDICTION_CACHE_DIR,
  cacheNamespace: "google-direct-defaults",
});
```

For another direct provider, pass its configured model instance in the same argument. For Vercel AI Gateway, pass a qualified model string and configure gateway credentials. Choose a model that supports PDF file inputs and the emitted JSON Schema, including dynamic keys. Provider schema dialects and PDF handling may differ. The example surfaces errors and disables automatic retries.

The adapter gets the shared prompt and JSON Schema from Python, validates cross-references with PredictFormSpec, and returns a spec in PDF points. Use a private cache directory. Successful predictions are reused for the same PDF, model, contract and namespace. Change the namespace when endpoint configuration or generation settings change. Concurrent first requests may both reach the provider. A live cache miss dispatches one generation through the chosen SDK provider.

## Track B — complete a scenario

Give the participant the scenario text and a FormSpec. In **oracle mode**, supply the reference spec. In **recovered mode**, supply the participant's Track A spec and use its field IDs throughout generation. The expected answers are an evaluator input. Both modes accept a direct AI SDK model instance:

```js
import { predictCompletion } from "./predict.mjs";

const submission = await predictCompletion({ model, spec, scenario, cacheDir, cacheNamespace });
```

With a Gateway model, try the locker fixture from this directory. The cache includes the spec and scenario in its key. A cache miss can incur a provider charge.

```sh
f=../../fixtures/locker
out=../../output/track-b
mkdir -p "$out"
node complete.mjs "$MODEL_ID" "$f/reference.json" "$f/scenarios/collection.txt" "$out/cache" > "$out/oracle.json"
python score_completion.py "$out/oracle.json" "$f/expected/collection.json" "$f/reference.json"

recovered="$f/predictions/receipt.json"  # or the JSON from your Track A run
node complete.mjs "$MODEL_ID" "$recovered" "$f/scenarios/collection.txt" "$out/cache" > "$out/recovered.json"
python score_completion.py "$out/recovered.json" "$f/expected/collection.json" "$f/reference.json" --recovered "$recovered"
```

The scorer aligns recovered IDs by their answer regions before comparing values or statuses with the scenario key. To try that alignment offline, substitute `"$f/submissions/collection.json"` for `"$out/recovered.json"` in the last command, using the supplied receipt prediction. Its `slot` matches reference field `locker`, and the saved submission scores 2/2.

### Same omission, two outcomes (offline)

From this directory, score the **same submission** twice. Only the expected scenario answers change.

```sh
f=../../fixtures/incident
for case in reviewer-unnamed incident-yes; do
  cat "$f/scenarios/$case.txt"
  python score_completion.py "$f/submissions/reviewer-omitted.json" "$f/expected/$case.json" "$f/reference.json"
done
```

| Scenario | Reviewer key | Value score | Explicit coverage | Complete |
| --- | --- | --- | --- | --- |
| Reviewer unnamed | `{"status":"missing"}` | 5/5 | 4/5 | Pass |
| Reviewer named Sam | `{"value":"Sam"}` | 4/5 | 4/5 | Fail |

The submission contains four explicit entries both times. The evaluator accepts an omitted applicable field when its expected status is missing. When the scenario supplies Sam, leaving that same box blank loses the point. The scorer reports numerator/denominator pairs, plus counts for omitted and unmatched entries.
