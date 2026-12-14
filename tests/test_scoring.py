import pytest

from emissions_evals.models import get_model
from emissions_evals.models.base import parse_json
from emissions_evals.runner import run
from emissions_evals.suites import SUITES
from emissions_evals.suites.anomaly import AnomalySuite
from emissions_evals.suites.calculate import CalculateSuite
from emissions_evals.suites.classify import ClassifySuite
from emissions_evals.suites.extract import ExtractSuite


def test_reference_model_scores_full_marks():
    report = run(get_model("reference"), list(SUITES))
    for name, s in report["suites"].items():
        assert all(c["pass"] for c in s["cases"]), name


def test_baseline_is_a_floor_not_a_ceiling():
    report = run(get_model("baseline"), list(SUITES))
    for name, s in report["suites"].items():
        assert not all(c["pass"] for c in s["cases"]), f"{name} baseline should not be perfect"


@pytest.mark.parametrize(
    "text",
    ['{"scope": 2}', 'Sure! ```json\n{"scope": 2}\n```', 'Answer: {"scope": 2} done'],
)
def test_parse_json_tolerates_wrapping(text):
    assert parse_json(text) == {"scope": 2}


def test_parse_json_returns_none_for_prose():
    assert parse_json("I think it is Scope 2.") is None


def test_classify_scope3_needs_category():
    s = ClassifySuite()
    case = {"scope": 3, "category": 6}
    assert s.score(case, {"scope": 3, "category": 6})["pass"]
    assert not s.score(case, {"scope": 3, "category": 4})["pass"]
    assert s.score(case, {"scope": "3", "category": "6"})["pass"]
    assert not s.score(case, None)["pass"]


def test_calculate_tolerance():
    s = CalculateSuite()
    case = {"kgco2e": 1000.0}
    assert s.score(case, {"kgco2e": 1009})["pass"]
    assert not s.score(case, {"kgco2e": 1011})["pass"]
    assert s.score(case, {"kgco2e": "oops"})["ape"] is None


def test_calculate_baseline_misses_unit_conversion():
    s = CalculateSuite()
    by_id = {c["id"]: c for c in s.cases}
    assert s.score(by_id["calc-019"], s.baseline(by_id["calc-019"]))["pass"]  # already kWh
    assert not s.score(by_id["calc-003"], s.baseline(by_id["calc-003"]))["pass"]  # therms


def test_extract_normalises_units_and_dates():
    s = ExtractSuite()
    case = {"gold": {"fuel": "diesel", "quantity": 9500, "unit": "litre",
                     "period_start": "2026-02-14", "period_end": "2026-02-14"}}
    ans = {"fuel": "Diesel", "quantity": "9500", "unit": "Litres",
           "period_start": "2026-02-14T00:00", "period_end": "2026-02-14"}
    assert s.score(case, ans)["pass"]
    ans["period_end"] = "14/02/2026"
    assert not s.score(case, ans)["fields"]["period_end"]


def test_anomaly_counts():
    s = AnomalySuite()
    case = {"anomalies": ["2024-08", "2025-03"]}
    r = s.score(case, {"anomalies": ["2024-08", "2025-01"]})
    assert (r["tp"], r["fp"], r["fn"]) == (1, 1, 1)
    assert s.score({"anomalies": []}, {"anomalies": []})["pass"]


def test_model_errors_fail_the_case_not_the_run():
    class Broken:
        name = "broken"

        def answer(self, suite, case):
            raise TimeoutError("api timeout")

    report = run(Broken(), ["classify"])
    cases = report["suites"]["classify"]["cases"]
    assert not any(c["pass"] for c in cases)
    assert cases[0]["error"].startswith("TimeoutError")


def test_every_prompt_asks_for_json():
    for cls in SUITES.values():
        s = cls()
        assert "JSON only" in s.full_prompt(s.cases[0])
