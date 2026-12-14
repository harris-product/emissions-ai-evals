"""emissions-evals run --model baseline --suite all"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .models import get_model
from .report import compare, scorecard
from .runner import run
from .suites import SUITES


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="emissions-evals")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="run suites against a model")
    r.add_argument("--model", default="baseline",
                   help="baseline, reference, or a Claude model id such as claude-sonnet-5-5")
    r.add_argument("--suite", default="all", help="all, or a comma-separated list")
    r.add_argument("--out", type=Path, help="write the full JSON report here")

    c = sub.add_parser("compare", help="compare saved reports")
    c.add_argument("reports", nargs="+", type=Path)

    sub.add_parser("list", help="list suites")

    args = p.parse_args(argv)

    if args.cmd == "list":
        for name, cls in SUITES.items():
            print(f"{name:10} {len(cls().cases):3} cases  {cls.description}")
        return 0

    if args.cmd == "compare":
        print(compare([json.loads(path.read_text()) for path in args.reports]), end="")
        return 0

    names = list(SUITES) if args.suite == "all" else args.suite.split(",")
    unknown = [n for n in names if n not in SUITES]
    if unknown:
        p.error(f"unknown suite(s): {', '.join(unknown)}")
    report = run(get_model(args.model), names)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(scorecard(report), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
