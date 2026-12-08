from importlib.resources import files
from typing import get_args

from .spec import FormSpec, PredictFormSpec, PredictionFormSpec


def prediction_instructions() -> str:
    """Read the model-facing pilot instructions packaged with the schema."""
    (version,) = get_args(PredictFormSpec.model_fields["schemaVersion"].annotation)
    return files(__package__).joinpath(f"predict_form_spec.{version}.md").read_text(encoding="utf-8")


__all__ = ["FormSpec", "PredictFormSpec", "PredictionFormSpec", "prediction_instructions"]
