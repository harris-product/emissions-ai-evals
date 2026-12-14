"""Run suites against a model and collect scores."""

from __future__ import annotations

from datetime import datetime, timezone

from . import __version__
from .data import factor_table
from .models.base import Model
from .suites import SUITES


def run(model: Model, suite_names: list[str]) -> dict:
    report = {
        "model": model.name,
        "harness_version": __version__,
        "factor_table": factor_table()["version"],
        "run_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "suites": {},
    }
    for name in suite_names:
        suite = SUITES[name]()
        cases = []
        for case in suite.cases:
            try:
                ans = model.answer(suite, case)
            except Exception as e:  # a failed call is a failed case, not a crashed run
                ans, err = None, f"{type(e).__name__}: {e}"
            else:
                err = None
            result = suite.score(case, ans)
            cases.append({"id": case["id"], "answer": ans, "error": err, **result})
        report["suites"][name] = {
            "description": suite.description,
            "summary": suite.summarise(cases),
            "cases": cases,
        }
    return report
