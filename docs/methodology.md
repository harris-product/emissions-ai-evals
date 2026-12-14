# Methodology

## What is being tested

An emissions inventory is a chain: find the activity, classify it, pull the
number off a document, check the number is sane, convert it and multiply it
by the right factor. An AI system can fail at any link, and a failure early
in the chain is invisible by the time it reaches a report. Each suite tests
one link on its own, so a score points at where a system breaks.

| Suite | Link in the chain | Typical real-world failure |
|---|---|---|
| classify | Boundary and categorisation | Own generation booked as Scope 2; landlord-controlled heating booked as Scope 1 |
| extract | Getting data off documents | Credit notes read as extra consumption; estimated reads treated as actual; US date order |
| anomaly | Data quality before calculation | A zero read or doubled bill flowing straight into the baseline |
| calculate | Conversion and arithmetic | Therms treated as kWh; miles treated as km; m3 of diesel treated as litres |

## Gold labels

- **classify** follows the GHG Protocol Corporate Standard and the Scope 3
  Standard under the operational control approach. Each case carries a note
  explaining the label. Cases that depend on a consolidation choice say which
  side of the boundary they sit on, so there is one defensible answer.
- **calculate** gold values come from a reference solver over a fixed factor
  table (`data/factors.yaml`), and four are also checked by hand in the
  tests. The factors are close to published UK conversion factors but are
  rounded and frozen for the eval. Models are told to use only the table, so
  the suite measures reasoning, not recall of factor values.
- **extract** gold values were written by hand. Where a document contains
  more than one number (a credit note, day and night units, a zero line) the
  gold is the figure an analyst should enter.
- **anomaly** series are generated with a fixed seed: two years of seasonal
  consumption with spikes, zero reads and drops injected at known months.
  Three meters have no anomalies, to count false alarms.

## Scoring

| Suite | Pass rule | Also reported |
|---|---|---|
| classify | Scope correct, and category correct if Scope 3 | Scope accuracy, Scope 3 category accuracy |
| calculate | Within 1% of the gold kgCO2e | Median absolute % error, unparseable replies |
| extract | All five fields correct (quantity within 0.5%, dates as ISO) | Per-field accuracy |
| anomaly | Exactly the right months flagged | Precision, recall, F1, false alarms on clean meters |

Replies must be a JSON object. A reply that cannot be parsed fails the case.
A model error (timeout, refusal) fails the case and is recorded; it never
stops the run.

## Baselines

- **baseline** is a set of simple heuristics: keyword rules, a regex, a
  naive multiplication that skips unit conversion and a robust z-score. It is
  a floor to beat and shows where shallow approaches break.
- **reference** returns the gold answers. It exists to prove the scorer gives
  full marks to a perfect answer.

## Known limits

- The datasets are small (84 cases). They are built to be read case by case,
  not to produce tight confidence intervals.
- Everything is in English with UK conventions.
- Factor values are fixed for the eval and are not for reporting.
- One run per model at default settings; there is no sampling of repeat runs
  yet.
