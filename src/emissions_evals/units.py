"""Unit conversion used by the reference solver.

Each emission factor has a base unit. An activity is converted into that unit
before it is multiplied by the factor. Unit handling is where models most often
go wrong, so the calculation suite leans on it.
"""

from __future__ import annotations

from .data import factor_table


def _conv() -> dict:
    return factor_table()["conversions"]


def to_base(quantity: float, unit: str, base: str) -> float:
    c = _conv()
    u = unit.strip()
    table = {
        "kWh": {"kWh": 1, "MWh": c["kWh_per_MWh"], "GWh": c["kWh_per_GWh"],
                "therm": c["kWh_per_therm"]},
        "litre": {"litre": 1, "m3": c["litres_per_m3"], "uk_gallon": c["litres_per_uk_gallon"]},
        "tonne.km": {"tonne.km": 1},
        "passenger.km": {"passenger.km": 1},
        "room.night": {"room.night": 1},
        "tonne": {"tonne": 1, "kg": c["tonnes_per_kg"]},
    }
    try:
        return quantity * table[base][u]
    except KeyError as e:
        raise ValueError(f"cannot convert {unit} to {base}") from e


def line_emissions(line: dict) -> float:
    """kgCO2e for one activity line of a calculation case."""
    t = factor_table()
    if "refrigerant" in line:
        kg = to_base(line["quantity"], line["unit"], "tonne") * 1000
        return kg * t["gwp"][line["refrigerant"]]
    f = t["factors"][line["factor"]]
    base = f["unit"].split("/", 1)[1]
    qty = line["quantity"]
    if "distance" in line:
        km = line["distance"] * (t["conversions"]["km_per_mile"] if line.get(
            "distance_unit") == "mile" else 1)
        qty = qty * km
        return qty * f["value"]
    return to_base(qty, line["unit"], base) * f["value"]


def case_emissions(case: dict) -> float:
    return sum(line_emissions(ln) for ln in case["lines"])
