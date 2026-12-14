"""Load the datasets and the shared factor table."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_jsonl(name: str, data_dir: Path = DATA_DIR) -> list[dict]:
    path = data_dir / f"{name}.jsonl"
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


@lru_cache
def factor_table(data_dir: Path = DATA_DIR) -> dict:
    with (data_dir / "factors.yaml").open() as f:
        return yaml.safe_load(f)


def factor_table_text() -> str:
    """The factor table as the model sees it in the prompt."""
    t = factor_table()
    lines = [f"Factor table {t['version']} (GWP basis: {t['gwp_basis']})", "Emission factors:"]
    for name, f in t["factors"].items():
        lines.append(f"- {name}: {f['value']} {f['unit']}")
    lines.append("Refrigerant GWP:")
    lines += [f"- {gas}: {gwp}" for gas, gwp in t["gwp"].items()]
    lines.append("Conversions:")
    lines += [f"- {k}: {v}" for k, v in t["conversions"].items()]
    return "\n".join(lines)
