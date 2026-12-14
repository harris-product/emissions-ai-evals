"""Turn a run into a short Markdown scorecard."""

from __future__ import annotations

HEADLINE = {
    "classify": ("accuracy", "Scope and category correct"),
    "calculate": ("within_1pct", "Within 1% of reference"),
    "extract": ("all_fields_correct", "All five fields correct"),
    "anomaly": ("f1", "F1 on flagged months"),
}


def scorecard(report: dict) -> str:
    lines = [
        f"## Scorecard: {report['model']}",
        "",
        f"Factor table {report['factor_table']}, harness {report['harness_version']}, "
        f"run {report['run_at']}.",
        "",
        "| Suite | Cases | Headline metric | Score |",
        "|---|---|---|---|",
    ]
    for name, s in report["suites"].items():
        key, label = HEADLINE[name]
        lines.append(f"| {name} | {s['summary']['cases']} | {label} | {s['summary'][key]:.0%} |")
    lines += ["", "### Failures", ""]
    for name, s in report["suites"].items():
        failed = [c["id"] for c in s["cases"] if not c["pass"]]
        lines.append(f"- **{name}**: {', '.join(failed) if failed else 'none'}")
    return "\n".join(lines) + "\n"


def compare(reports: list[dict]) -> str:
    """Side-by-side headline scores for several runs."""
    names = list(HEADLINE)
    head = "| Model | " + " | ".join(names) + " |"
    lines = [head, "|---" * (len(names) + 1) + "|"]
    for r in reports:
        cells = []
        for n in names:
            s = r["suites"].get(n)
            cells.append(f"{s['summary'][HEADLINE[n][0]]:.0%}" if s else "–")
        lines.append(f"| {r['model']} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"
