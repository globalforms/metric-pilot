from importlib.resources import files

from .spec import FormSpec, PredictFormSpec, PredictionFormSpec


def prediction_instructions() -> str:
    """Read the model-facing pilot instructions packaged with the schema."""
    return files(__package__).joinpath("predict_form_spec.md").read_text(encoding="utf-8")


__all__ = ["FormSpec", "PredictFormSpec", "PredictionFormSpec", "prediction_instructions"]
