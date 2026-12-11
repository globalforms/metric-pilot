"""Offline checks for the Python starter, using the SDK's HTTP transport."""

import base64
from concurrent.futures import ThreadPoolExecutor, TimeoutError
import hashlib
from importlib.util import find_spec
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import re
from types import SimpleNamespace
import unittest

if find_spec("openai") is None:
    raise unittest.SkipTest("Install the gateway extra to run the Gateway transport tests")

import httpx
from openai import OpenAI
from pydantic import ValidationError

from contract import completion_contract, prediction_contract, validate_completion
from gateway import GATEWAY_URL, predict_completion, predict_form_spec

FIXTURE = Path(__file__).resolve().parents[2] / "fixtures" / "locker"
MODEL = "test/mock"


def read_json(path):
    return json.loads((FIXTURE / path).read_text(encoding="utf-8"))


def mock_gateway(handler):
    def respond(request):
        assert str(request.url) == f"{GATEWAY_URL}/responses"
        assert request.headers["Authorization"] == "Bearer mock"
        payload = handler(json.loads(request.content))
        return httpx.Response(200, json={
            "id": "resp_mock", "object": "response", "created_at": 0, "model": MODEL,
            "status": "completed", "output": [{
                "id": "msg_mock", "role": "assistant", "type": "message", "status": "completed",
                "content": [{"type": "output_text", "annotations": [], "text": json.dumps(payload)}],
            }],
        })

    return OpenAI(api_key="mock", base_url=GATEWAY_URL, max_retries=0,
                  http_client=httpx.Client(transport=httpx.MockTransport(respond)))


class GatewayTests(unittest.TestCase):
    def test_track_a_payload_cache_and_cross_references(self):
        pdf = (FIXTURE / "locker.pdf").read_bytes()
        prediction = read_json("reference.json")
        calls = []
        contract = prediction_contract()
        self.assertEqual(contract["schemaVersion"], "pilot-2")
        self.assertEqual(contract["schema"]["properties"]["schemaVersion"]["const"], "pilot-2")
        self.assertEqual(contract["promptSha256"], hashlib.sha256(contract["prompt"].encode()).hexdigest())

        def handler(request):
            calls.append(request)
            content, = request["input"][0]["content"]
            self.assertEqual(content["type"], "input_file")
            self.assertEqual(base64.b64decode(content["file_data"].split(",", 1)[1]), pdf)
            self.assertEqual(request["instructions"], contract["prompt"])
            self.assertEqual(request["text"]["format"]["schema"], contract["schema"])
            return prediction

        with TemporaryDirectory() as temp, mock_gateway(handler) as client:
            cache = Path(temp)
            self.assertEqual(predict_form_spec(MODEL, pdf, cache, client=client), prediction)
            self.assertEqual(predict_form_spec(MODEL, pdf, cache), prediction)
            self.assertEqual(len(calls), 1)
            next(iter(prediction["fields"].values()))["regions"] = ["absent"]
            with self.assertRaisesRegex(ValidationError, "Unknown or multiply owned region"):
                predict_form_spec(MODEL, pdf, cache / "invalid", client=client)
            self.assertEqual(list((cache / "invalid").glob("*.json")), [])
            with self.assertRaisesRegex(RuntimeError, "Previous dispatch"):
                predict_form_spec(MODEL, pdf, cache / "invalid", client=client)
            self.assertEqual(len(calls), 2)

    def test_completion_value_contract_matches_local_validation(self):
        spec = read_json("reference.json")
        schema = completion_contract(spec)["schema"]
        string_schema = schema["$defs"]["entry"]["oneOf"][0]["properties"]["value"]["anyOf"][0]
        pattern = re.compile(string_schema["pattern"])
        for value in ("", " ", "\t\r\n", "\x1c", "\u0085", "\u2003", "\ufeff", " A "):
            with self.subTest(value=value):
                valid = bool(value.strip())
                self.assertEqual(bool(pattern.search(value)), valid)
                entry = {"locker": {"value": value}}
                if valid:
                    self.assertEqual(validate_completion(spec["fields"], entry), entry)
                else:
                    with self.assertRaises(ValueError):
                        validate_completion(spec["fields"], entry)
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                validate_completion(spec["fields"], {"locker": {"value": value}})
        for value in (False, 0, 0.25):
            entry = {"locker": {"value": value}}
            self.assertEqual(validate_completion(spec["fields"], entry), entry)

    def test_concurrent_misses_dispatch_once_for_each_track(self):
        pdf = (FIXTURE / "locker.pdf").read_bytes()
        spec = read_json("reference.json")
        scenario = (FIXTURE / "scenarios/collection.txt").read_text(encoding="utf-8")
        cases = [
            (predict_form_spec, (MODEL, pdf), spec),
            (predict_completion, (MODEL, spec, scenario), {"locker": {"value": "B-14"}}),
        ]
        for predict, args, expected in cases:
            with self.subTest(track=predict.__name__):
                entered = Event()
                release = Event()
                second_started = Event()
                calls = []

                def create_response(**request):
                    calls.append(request)
                    if len(calls) == 1:
                        entered.set()
                        self.assertTrue(release.wait(10))
                    return SimpleNamespace(status="completed", output_text=json.dumps(expected))

                client = SimpleNamespace(responses=SimpleNamespace(create=create_response))
                with TemporaryDirectory() as temp:
                    cache = Path(temp)

                    def second_call():
                        second_started.set()
                        return predict(*args, cache, client=client)

                    with ThreadPoolExecutor(max_workers=2) as pool:
                        first = pool.submit(predict, *args, cache, client=client)
                        try:
                            if not entered.wait(10):
                                first.result(timeout=1)
                                self.fail('First request did not reach the mocked transport')
                            second = pool.submit(second_call)
                            self.assertTrue(second_started.wait(5))
                            with self.assertRaises(TimeoutError):
                                second.result(timeout=0.25)
                        finally:
                            release.set()
                        self.assertEqual(first.result(timeout=5), expected)
                        self.assertEqual(second.result(timeout=5), expected)
                    self.assertEqual(len(calls), 1)

    def test_track_b_uses_spec_ids_and_scenario(self):
        oracle = read_json("reference.json")
        recovered = read_json("predictions/receipt.json")
        scenario = (FIXTURE / "scenarios/collection.txt").read_text(encoding="utf-8")
        calls = []

        def handler(request):
            content, = request["input"][0]["content"]
            self.assertEqual(content["type"], "input_text")
            case = json.loads(content["text"])
            calls.append(case)
            field = "slot" if "slot" in case["spec"]["fields"] else "locker"
            self.assertIn(field, request["text"]["format"]["schema"]["properties"])
            return {field: {"value": "B-14"}}

        with TemporaryDirectory() as temp, mock_gateway(handler) as client:
            cache = Path(temp)
            self.assertEqual(predict_completion(MODEL, oracle, scenario, cache, client=client),
                             {"locker": {"value": "B-14"}})
            self.assertEqual(predict_completion(MODEL, oracle, scenario, cache),
                             {"locker": {"value": "B-14"}})
            self.assertEqual(predict_completion(MODEL, recovered, scenario, cache, client=client),
                             {"slot": {"value": "B-14"}})
            predict_completion(MODEL, oracle, scenario + " Additional facts.", cache, client=client)
            self.assertEqual(calls, [
                {"spec": oracle, "scenario": scenario},
                {"spec": recovered, "scenario": scenario},
                {"spec": oracle, "scenario": scenario + " Additional facts."},
            ])


if __name__ == "__main__":
    unittest.main()
