"""Offline models: a heuristic baseline and a reference answer key.

The baseline is a floor to beat, not a ceiling. The reference model returns
the gold answers and exists to prove the scoring code gives full marks.
"""

from __future__ import annotations

from ..suites.base import Suite
from .base import Model


class BaselineModel(Model):
    name = "baseline"

    def answer(self, suite: Suite, case: dict) -> dict | None:
        return suite.baseline(case)


class ReferenceModel(Model):
    name = "reference"

    def answer(self, suite: Suite, case: dict) -> dict | None:
        if suite.name == "classify":
            return {"scope": case["scope"], "category": case["category"]}
        if suite.name == "calculate":
            return {"kgco2e": case["kgco2e"]}
        if suite.name == "extract":
            return dict(case["gold"])
        if suite.name == "anomaly":
            return {"anomalies": case["anomalies"]}
        raise ValueError(suite.name)
