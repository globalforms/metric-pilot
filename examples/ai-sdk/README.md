# Track A starter with the Vercel AI SDK

From the metric-pilot root, run `uv sync --locked`, then activate the environment with `source .venv/bin/activate`. In this directory run `npm ci` and `npm test` (tested with Node 24). The test uses a mock model and the locker PDF. Set `PYTHON` to choose another interpreter with the local metric-pilot package installed.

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
