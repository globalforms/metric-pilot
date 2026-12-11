# Incident annotation app

The local editor opens the synthetic incident fixture and exports FormSpec candidates. It uses the full-page PNG and PDF-point page size from the [review manifest](../../fixtures/incident/review.json). The box editor is loaded at build time from an accessible Form2Agent checkout at `c44edb8` or a compatible revision. The local bundle contains that component. Keep the bundle local.

## Run locally

From the repository root with Node.js 22.12+ and uv installed:

```sh
npm --prefix apps/annotation ci
FORM2AGENT_CHECKOUT=/absolute/path/to/form2agent npm --prefix apps/annotation run build
uv run --locked python apps/annotation/serve.py
```

Open [the incident editor](http://127.0.0.1:8765). Select the **Yes** region, drag it or resize it with its lower-right handle, then choose **Export FormSpec**. Use **Open FormSpec** to load the downloaded JSON against the same source. The server validates imports and exports with the existing FormSpec model and checks that every anchor fits the incident page.

The [pilot notebook](../../pilot/notebooks/GlobalForms-metric-pilot.ipynb) shows the fixture's scoring examples. The [translation harness](translation/README.md) is a separate workflow.

## Browser regression

With the app built, install Chromium once and run the test from the repository root:

```sh
uv run --locked --with playwright python -m playwright install chromium
uv run --locked --with playwright python apps/annotation/test_roundtrip.py
```

The test starts a loopback server on an ephemeral port and checks an untouched round trip, a move at 150% zoom, and reimport back at 75%.
