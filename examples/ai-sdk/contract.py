"""Bridge to the installed metric-pilot contract used by all providers."""
import json
import sys

from globalforms import PredictFormSpec, prediction_instructions

if sys.argv[1] == "export":
    print(json.dumps({"schema": PredictFormSpec.model_json_schema(), "prompt": prediction_instructions()}))
elif sys.argv[1] == "validate":
    spec = PredictFormSpec.model_validate_json(sys.stdin.buffer.read())
    print(spec.model_dump_json(exclude_unset=True))
else:
    raise SystemExit("Expected export or validate")
