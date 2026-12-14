"""Calculate kgCO2e from an activity description and a fixed factor table.

Cases mix units on purpose (MWh, therms, m3, UK gallons, miles, kg) so a model
has to convert before it multiplies.
"""

from __future__ import annotations

import statistics

from ..data import factor_table, factor_table_text
from .base import Suite

TOLERANCE = 0.01  # within 1% of the reference answer counts as a pass


class CalculateSuite(Suite):
    name = "calculate"
    description = "kgCO2e from activity data, with unit conversion"
    answer_format = '{"kgco2e": number}'

    def prompt(self, case: dict) -> str:
        return (
            "Calculate the total emissions in kgCO2e for the activity below. Use only "
            "the factor table and conversions given. For freight multiply tonnes by km, "
            "for flights multiply passengers by km.\n\n"
            f"{factor_table_text()}\n\nActivity: {case['text']}"
        )

    def baseline(self, case: dict) -> dict:
        """Multiplies quantity by factor and skips every unit conversion.

        This is the classic mistake the suite exists to catch.
        """
        t = factor_table()
        total = 0.0
        for ln in case["lines"]:
            if "refrigerant" in ln:
                total += ln["quantity"] * t["gwp"][ln["refrigerant"]]
            else:
                qty = ln["quantity"] * ln.get("distance", 1)
                total += qty * t["factors"][ln["factor"]]["value"]
        return {"kgco2e": total}

    def score(self, case: dict, answer: dict | None) -> dict:
        try:
            got = float(answer["kgco2e"])  # type: ignore[index]
        except (TypeError, KeyError, ValueError):
            return {"pass": False, "ape": None}
        ape = abs(got - case["kgco2e"]) / case["kgco2e"]
        return {"pass": ape <= TOLERANCE, "ape": round(ape, 4)}

    def summarise(self, results: list[dict]) -> dict:
        apes = [r["ape"] for r in results if r["ape"] is not None]
        return {
            "cases": len(results),
            "within_1pct": round(sum(r["pass"] for r in results) / len(results), 3),
            "median_abs_pct_error": round(statistics.median(apes), 4) if apes else None,
            "unparseable": sum(r["ape"] is None for r in results),
        }
