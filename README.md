# emissions-ai-evals

How good is an AI model at the everyday work of carbon accounting? This repo scores it.

Emissions software is moving from forms and spreadsheets to AI agents that read invoices, classify activities and calculate inventories. Before an agent touches a number that ends up in an audited disclosure, you need to know where it goes wrong. Generic benchmarks don't tell you that. These evals do, one link of the inventory chain at a time.

## The four suites

| Suite | Cases | What the model has to do |
|---|---|---|
| `classify` | 40 | Put an activity into Scope 1, 2 or 3, and the right Scope 3 category. Covers all 15 categories plus boundary traps. |
| `calculate` | 20 | Work out kgCO2e from activity data and a fixed factor table, converting therms, MWh, m3, UK gallons, miles and kg along the way. |
| `extract` | 12 | Read a utility or fuel invoice and return fuel, quantity, unit and billing period. Includes credit notes, day and night splits and mixed date formats. |
| `anomaly` | 12 | Spot the wrong months in two years of meter data: spikes, zero reads and drops on top of normal seasonality. |

Each case is a line of JSON in [`data/`](data), readable on its own. How the gold answers were set, and how each suite is scored, is in [docs/methodology.md](docs/methodology.md).

## Results

The heuristic baseline (keyword rules, a regex, multiplication without unit conversion and a robust z-score) sets the floor:

| Model | classify | calculate | extract | anomaly (F1) |
|---|---|---|---|---|
| baseline | 75% | 55% | 17% | 67% |
| reference (gold answers) | 100% | 100% | 100% | 100% |

What the baseline shows:

- **calculate:** a model that forgets to convert units lands within 1% on only 55% of cases. Every miss is a unit error.
- **classify:** keywords get most Scope 1 and 2 cases right. They fail on boundary cases, such as fuel burned in your own power plant (Scope 1, not Scope 2) or heating controlled by your landlord (Scope 3 category 8, not Scope 1).
- **anomaly:** comparing each month with the same month a year earlier finds every injected anomaly. But it also flags the healthy comparison month, so precision is 50%.

Claude results go here once they've been run. The `Run evals against Claude` workflow in GitHub Actions runs any model and saves the full report.

## Quick start

```bash
pip install -e ".[dev]"
emissions-evals list
emissions-evals run --model baseline
emissions-evals run --model baseline --suite calculate,extract --out reports/baseline.json
```

Against Claude:

```bash
pip install -e ".[anthropic]"
export ANTHROPIC_API_KEY=...
emissions-evals run --model claude-sonnet-5-5 --out reports/sonnet.json
emissions-evals compare reports/baseline.json reports/sonnet.json
```

Every run writes a scorecard to the terminal. With `--out` it also saves a JSON report with each case's answer and score, so you can read the failures, not just the totals.

## Design decisions

- **One link at a time.** A wrong inventory total doesn't tell you what broke. Separate suites do.
- **The factor table is in the prompt.** The calculate suite tests reasoning and unit handling, not whether the model has memorised this year's conversion factors.
- **Gold answers you can argue with.** Every classification case has a one-line note with the reason for its label, and boundary cases state which consolidation approach applies.
- **Failures are data.** A timeout or an unparseable reply fails that case and is recorded. It never crashes the run.
- **Offline by default.** CI runs the baseline and the reference model with no API key, so the harness is tested on every push.

## Adding a case

1. Add a line to the right file in `data/`. For `calculate`, describe the activity lines and let the reference solver work out the gold value.
2. Run `pytest`. The dataset tests check IDs, labels, factor names and gold values.
3. Open a pull request with a sentence on what real-world failure the case represents.

## Roadmap

- More extraction cases from real document layouts (PDF text, scanned tables)
- Scope 3 category 1 spend-based cases with currency and inflation adjustments
- Repeat runs per model to report variance
- A suite on explaining a number to an auditor, graded against a rubric

## Licence

MIT. Factor values in `data/factors.yaml` are fixed for evaluation and are not for reporting.
