"""Classify an activity into Scope 1, 2 or 3, and the Scope 3 category.

Gold labels follow the GHG Protocol Corporate Standard and the Scope 3
Standard, assuming the operational control approach.
"""

from __future__ import annotations

from .base import Suite

CATEGORIES = {
    1: "Purchased goods and services", 2: "Capital goods",
    3: "Fuel- and energy-related activities", 4: "Upstream transportation and distribution",
    5: "Waste generated in operations", 6: "Business travel", 7: "Employee commuting",
    8: "Upstream leased assets", 9: "Downstream transportation and distribution",
    10: "Processing of sold products", 11: "Use of sold products",
    12: "End-of-life treatment of sold products", 13: "Downstream leased assets",
    14: "Franchises", 15: "Investments",
}

# Ordered: the first rule that matches wins. Generic keywords only, so the
# baseline shows how far surface cues get and where they break.
RULES: list[tuple[tuple[str, ...], int, int | None]] = [
    (("refrigerant", "leak"), 1, None),
    (("franchise",), 3, 14),
    (("equity", "investment"), 3, 15),
    (("tenant",), 3, 13),
    (("lease",), 3, 8),
    (("well-to-tank", "transmission and distribution"), 3, 3),
    (("end of life",), 3, 12),
    (("landfill", "waste"), 3, 5),
    (("flight", "hotel", "business trip"), 3, 6),
    (("commut",), 3, 7),
    (("haulage", "freight", "warehousing"), 3, 4),
    (("machine", "construction"), 3, 2),
    (("electricity", "steam", "district", "chilled water"), 2, None),
    (("natural gas", "diesel", "petrol", "lpg"), 1, None),
]


class ClassifySuite(Suite):
    name = "classify"
    description = "Scope 1/2/3 and Scope 3 category for an activity description"
    answer_format = '{"scope": 1 | 2 | 3, "category": 1-15 or null}'

    def prompt(self, case: dict) -> str:
        cats = "\n".join(f"{k}. {v}" for k, v in CATEGORIES.items())
        return (
            "You are a carbon accountant applying the GHG Protocol with the operational "
            "control approach. Classify the activity below from the reporting company's "
            "point of view.\nGive the scope. If it is Scope 3, give the category number; "
            f"otherwise category is null.\n\nScope 3 categories:\n{cats}\n\n"
            f"Activity: {case['text']}"
        )

    def baseline(self, case: dict) -> dict:
        text = case["text"].lower()
        for words, scope, cat in RULES:
            if any(w in text for w in words):
                return {"scope": scope, "category": cat}
        return {"scope": 3, "category": 1}

    def score(self, case: dict, answer: dict | None) -> dict:
        if not answer:
            return {"pass": False, "scope_ok": False, "category_ok": False}
        scope_ok = _int(answer.get("scope")) == case["scope"]
        cat_ok = scope_ok and (case["scope"] != 3 or _int(answer.get("category")) == case[
            "category"])
        return {"pass": scope_ok and cat_ok, "scope_ok": scope_ok, "category_ok": cat_ok}

    def summarise(self, results: list[dict]) -> dict:
        n = len(results)
        s3 = [r for r, c in zip(results, self.cases, strict=True) if c["scope"] == 3]
        return {
            "cases": n,
            "accuracy": _ratio(sum(r["pass"] for r in results), n),
            "scope_accuracy": _ratio(sum(r["scope_ok"] for r in results), n),
            "scope3_category_accuracy": _ratio(sum(r["category_ok"] for r in s3), len(s3)),
        }


def _int(v) -> int | None:
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _ratio(a: int, b: int) -> float:
    return round(a / b, 3) if b else 0.0
