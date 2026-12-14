import pytest

from emissions_evals.data import factor_table, load_jsonl
from emissions_evals.suites import SUITES
from emissions_evals.units import case_emissions


@pytest.mark.parametrize("name", list(SUITES))
def test_ids_unique(name):
    ids = [c["id"] for c in load_jsonl(name)]
    assert len(ids) == len(set(ids))


def test_classify_labels_valid():
    for c in load_jsonl("classify"):
        assert c["scope"] in (1, 2, 3)
        if c["scope"] == 3:
            assert 1 <= c["category"] <= 15
        else:
            assert c["category"] is None


def test_every_scope3_category_covered():
    cats = {c["category"] for c in load_jsonl("classify") if c["scope"] == 3}
    assert cats == set(range(1, 16))


def test_calculation_gold_matches_reference_solver():
    for c in load_jsonl("calculate"):
        assert case_emissions(c) == pytest.approx(c["kgco2e"], abs=0.01), c["id"]


def test_hand_checked_calculations():
    gold = {c["id"]: c["kgco2e"] for c in load_jsonl("calculate")}
    assert gold["calc-001"] == pytest.approx(1250 * 1000 * 0.183)
    assert gold["calc-003"] == pytest.approx(18400 * 29.3071 * 0.183, abs=0.01)
    assert gold["calc-007"] == pytest.approx(14 * 2088)
    assert gold["calc-010"] == pytest.approx(9 * 210 * 1.609344 * 0.107, abs=0.01)


def test_calculation_factors_exist():
    t = factor_table()
    for c in load_jsonl("calculate"):
        for ln in c["lines"]:
            assert ln.get("factor") in t["factors"] or ln.get("refrigerant") in t["gwp"]


def test_anomaly_gold_months_are_in_series():
    for c in load_jsonl("anomaly"):
        months = {p["month"] for p in c["series"]}
        assert set(c["anomalies"]) <= months
        assert len(c["series"]) == 24


def test_some_meters_are_clean():
    assert sum(not c["anomalies"] for c in load_jsonl("anomaly")) >= 2
