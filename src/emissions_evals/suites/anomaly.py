"""Flag anomalous months in two years of monthly meter data.

Anomalies are injected spikes, zero reads and sharp drops on top of normal
seasonality. Some meters have none, to measure false alarms.
"""

from __future__ import annotations

import statistics

from .base import Suite


class AnomalySuite(Suite):
    name = "anomaly"
    description = "Spikes, zero reads and drops in monthly meter data"
    answer_format = '{"anomalies": ["YYYY-MM", ...]}  (empty list if none)'

    def prompt(self, case: dict) -> str:
        rows = "\n".join(f"{p['month']}: {p['kwh']} kWh" for p in case["series"])
        return (
            "You review meter data before it goes into an emissions inventory. List the "
            "months whose readings look wrong (meter faults, missed reads or one-off "
            "errors) rather than normal seasonal variation.\n\n"
            f"Meter: {case['meter']} ({case['fuel']})\n{rows}"
        )

    def baseline(self, case: dict, threshold: float = 3.5) -> dict:
        """Robust z-score of each month against the same month in the other year."""
        vals = [p["kwh"] for p in case["series"]]
        months = [p["month"] for p in case["series"]]
        ratios = []
        for i, v in enumerate(vals):
            other = vals[(i + 12) % 24]
            ratios.append(v / other if other else 0.0)
        med = statistics.median(ratios)
        mad = statistics.median(abs(r - med) for r in ratios) or 1e-9
        flagged = [m for m, r, v in zip(months, ratios, vals, strict=True)
                   if v == 0 or abs(r - med) / (1.4826 * mad) > threshold]
        return {"anomalies": flagged}

    def score(self, case: dict, answer: dict | None) -> dict:
        got = set((answer or {}).get("anomalies") or [])
        want = set(case["anomalies"])
        tp, fp, fn = len(got & want), len(got - want), len(want - got)
        return {"pass": fp == 0 and fn == 0, "tp": tp, "fp": fp, "fn": fn,
                "clean_meter": not want}

    def summarise(self, results: list[dict]) -> dict:
        tp = sum(r["tp"] for r in results)
        fp = sum(r["fp"] for r in results)
        fn = sum(r["fn"] for r in results)
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        clean = [x for x in results if x["clean_meter"]]
        return {
            "cases": len(results),
            "precision": round(p, 3),
            "recall": round(r, 3),
            "f1": round(2 * p * r / (p + r), 3) if p + r else 0.0,
            "exact_match": round(sum(x["pass"] for x in results) / len(results), 3),
            "false_alarms_on_clean_meters": sum(x["fp"] for x in clean),
        }
