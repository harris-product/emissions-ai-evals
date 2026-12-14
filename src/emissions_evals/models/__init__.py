"""Things that answer eval cases."""

from .base import Model
from .heuristic import BaselineModel, ReferenceModel


def get_model(name: str) -> Model:
    if name == "baseline":
        return BaselineModel()
    if name == "reference":
        return ReferenceModel()
    if name.startswith("claude"):
        from .anthropic_model import AnthropicModel

        return AnthropicModel(name)
    raise ValueError(f"unknown model {name!r}: use baseline, reference or a Claude model id")


__all__ = ["Model", "get_model"]
