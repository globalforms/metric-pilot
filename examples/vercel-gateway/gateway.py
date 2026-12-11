"""Generate pilot submissions through the Vercel AI Gateway Responses API."""

import base64
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from filelock import FileLock
import typer

from contract import completion_contract, prediction_contract, validate_completion, validate_prediction

app = typer.Typer(help=__doc__, add_completion=False)
GATEWAY_URL = "https://ai-gateway.vercel.sh/v1"


def generate_cached(*, model, name, contract, content, validate, cache_dir, client=None):
    request = {
        "model": model,
        "instructions": contract["prompt"],
        "input": [{"type": "message", "role": "user", "content": content}],
        # The pilot contract permits dynamic keys and sparse objects.
        "text": {"format": {
            "type": "json_schema", "name": name, "schema": contract["schema"], "strict": False,
        }},
        "store": False,
    }
    key = hashlib.sha256(json.dumps([GATEWAY_URL, request], sort_keys=True).encode()).hexdigest()
    cache_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = cache_dir / f"{key}.json"
    # Hold the per-request lock through dispatch and atomic publication.
    with FileLock(cache_dir / f"{key}.lock"):
        try:
            cached = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            pass
        else:
            return validate(json.loads(cached))

        attempt = cache_dir / f"{key}.attempt"
        if attempt.exists():
            raise RuntimeError(f"Previous dispatch has no usable result. Inspect {attempt} before retrying.")

        if client is None:
            from openai import OpenAI

            api_key = os.getenv("AI_GATEWAY_API_KEY") or os.getenv("VERCEL_OIDC_TOKEN")
            if not api_key:
                raise ValueError("Set AI_GATEWAY_API_KEY or VERCEL_OIDC_TOKEN for live generation")
            with OpenAI(api_key=api_key, base_url=GATEWAY_URL, max_retries=0) as gateway:
                result = dispatch(gateway, request, validate, attempt)
        else:
            result = dispatch(client, request, validate, attempt)

        handle = NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache_dir, delete=False)
        temp = Path(handle.name)
        try:
            with handle:
                json.dump(result, handle, allow_nan=False)
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
        attempt.unlink()
        return result


def dispatch(client, request, validate, attempt):
    attempt.touch(mode=0o600, exist_ok=False)
    response = client.responses.create(**request)
    if response.status != "completed" or not response.output_text:
        raise ValueError(f"Gateway returned no complete JSON output ({response.status})")
    return validate(json.loads(response.output_text))


def predict_form_spec(model, pdf, cache_dir, *, client=None):
    data = base64.b64encode(pdf).decode("ascii")
    return generate_cached(
        model=model, name="form_spec", contract=prediction_contract(),
        content=[{"type": "input_file", "filename": "form.pdf", "file_data": f"data:application/pdf;base64,{data}"}],
        validate=validate_prediction, cache_dir=cache_dir, client=client,
    )


def predict_completion(model, spec, scenario, cache_dir, *, client=None):
    return generate_cached(
        model=model, name="completion", contract=completion_contract(spec),
        content=[{"type": "input_text", "text": json.dumps({"spec": spec, "scenario": scenario})}],
        validate=lambda value: validate_completion(spec["fields"], value),
        cache_dir=cache_dir, client=client,
    )


@app.command()
def predict(model: str, pdf: Path, cache_dir: Path) -> None:
    """Generate a Track A FormSpec from a blank PDF."""
    print(json.dumps(predict_form_spec(model, pdf.read_bytes(), cache_dir)))


@app.command()
def complete(model: str, spec: Path, scenario: Path, cache_dir: Path) -> None:
    """Generate a Track B submission using an oracle or recovered FormSpec."""
    value = predict_completion(model, json.loads(spec.read_text(encoding="utf-8")),
                               scenario.read_text(encoding="utf-8"), cache_dir)
    print(json.dumps(value))


if __name__ == "__main__":
    app()
