"""Extract fuel, quantity, unit and billing period from energy invoices."""

from __future__ import annotations

import re
from datetime import datetime

from .base import Suite

FIELDS = ("fuel", "quantity", "unit", "period_start", "period_end")
FUELS = ("electricity", "natural_gas", "diesel", "petrol", "lpg", "district_heat")
UNIT_ALIASES = {
    "kwh": "kWh", "mwh": "MWh", "gwh": "GWh", "therm": "therm", "therms": "therm",
    "l": "litre", "litre": "litre", "litres": "litre", "liter": "litre", "liters": "litre",
}


class ExtractSuite(Suite):
    name = "extract"
    description = "Structured fields from utility and fuel invoices"
    answer_format = (
        '{"fuel": one of ' + " | ".join(FUELS) + ', "quantity": number, '
        '"unit": "kWh" | "MWh" | "GWh" | "therm" | "litre", '
        '"period_start": "YYYY-MM-DD", "period_end": "YYYY-MM-DD"}'
    )

    def prompt(self, case: dict) -> str:
        return (
            "Extract the energy consumption from this document for an emissions "
            "inventory. Report the consumption figure that should be used, in the unit "
            "the document states. If the document covers one delivery date, use it for "
            "both start and end. Dates are UK format unless stated.\n\n"
            f"Document:\n{case['text']}"
        )

    def baseline(self, case: dict) -> dict:
        """Regex for the first number followed by a unit, and the first two dates."""
        text = case["text"]
        out: dict = {}
        low = text.lower()
        for fuel, words in (("lpg", ("lpg",)), ("district_heat", ("heat network", "heat supplied")),
                            ("natural_gas", ("gas",)), ("diesel", ("diesel",)),
                            ("petrol", ("petrol",)), ("electricity", ("electric", "power"))):
            if any(w in low for w in words):
                out["fuel"] = fuel
                break
        m = re.search(r"([\d,]+(?:\.\d+)?)\s*(kWh|MWh|GWh|therms?|L|litres?)\b", text)
        if m:
            out["quantity"] = float(m.group(1).replace(",", ""))
            out["unit"] = UNIT_ALIASES.get(m.group(2).lower(), m.group(2))
        dates = re.findall(r"\b(\d{2})/(\d{2})/(\d{4})\b", text)
        if dates:
            iso = [f"{y}-{mo}-{d}" for d, mo, y in dates]
            out["period_start"], out["period_end"] = iso[0], iso[-1]
        return out

    def score(self, case: dict, answer: dict | None) -> dict:
        gold = case["gold"]
        answer = answer or {}
        ok = {
            "fuel": str(answer.get("fuel", "")).lower() == gold["fuel"],
            "quantity": _close(answer.get("quantity"), gold["quantity"]),
            "unit": UNIT_ALIASES.get(str(answer.get("unit", "")).lower()) == gold["unit"],
            "period_start": _date(answer.get("period_start")) == gold["period_start"],
            "period_end": _date(answer.get("period_end")) == gold["period_end"],
        }
        return {"pass": all(ok.values()), "fields": ok}

    def summarise(self, results: list[dict]) -> dict:
        n = len(results)
        per_field = {f: round(sum(r["fields"][f] for r in results) / n, 3) for f in FIELDS}
        return {
            "cases": n,
            "all_fields_correct": round(sum(r["pass"] for r in results) / n, 3),
            "field_accuracy": per_field,
        }


def _close(got, want: float, tol: float = 0.005) -> bool:
    try:
        return abs(float(got) - want) <= tol * abs(want)
    except (TypeError, ValueError):
        return False


def _date(v) -> str | None:
    if not isinstance(v, str):
        return None
    try:
        return datetime.strptime(v.strip()[:10], "%Y-%m-%d").date().isoformat()
    except ValueError:
        return None
