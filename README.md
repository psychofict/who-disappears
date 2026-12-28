# Who disappears

An analysis script can lose people without any error. By default pandas, R's `read.csv` and readr read Namibia's country code, `NA`, as a missing value, so a later step can drop the person who lives there. This repository holds a pilot study of that kind of failure in scripts written by AI models, and `stillcounted`, a small tool that looks for it in yours.

## What the pilot found (December 2026)

AI models wrote scripts for three everyday analysis tasks. I planted 13 invented records, one at a time, and counted only scripts that were right on the file without the record.

| Model that wrote the script | Right without the planted record | Of those, silently wrong on at least one record |
|:--|--:|--:|
| Claude Opus (5.6 in 29 runs, 5.5 in one) | 30 of 30 | 0 of 30 |
| Gemma 4 e4b, run locally | 49 of 60 | 49 of 49 |
| Qwen 3.5 9B, run locally | 7 of 20 | 7 of 7 |

Every one of the 56 otherwise correct scripts by the two small models lost the same invented person from Namibia. Two loading rules (keep NA, NULL and blanks as text, and read postcodes as text) would remove most of the errors and leave 18, in 9 scripts. I make no claim that published research is affected.

## The tool

```
cd tool
python3 -m stillcounted --input customers.csv --output result.json -- python analysis.py
```

It adds one invented person to a copy of your data, runs your script, does the same with a harmless twin, and compares the two results. You do not need to know the right answer. `tool/README.md` says what each verdict means and what it cannot do.

On 85 scripts it had not seen, taken from OpenAI agents' runs in [A. J. King's study](https://github.com/AlexanderJulianKing/silent-precondition-traps), 68 gave a wrong result. It reported 56, could not judge 10 and missed 2. It also wrongly flagged 5 of the 17 that were right. Those faults are known and not fixed yet (`RESULTS.md`), so treat it as a first version.

## What is here

| Path | What it is |
|:--|:--|
| `PROTOCOL.md` | The design, written before each run, with dated changes |
| `RESULTS.md` | Every result, the earlier work, and the limits |
| `runs/` | Every reply from the models |
| `results/` | Every score |
| `tool/` | `stillcounted`, its 13 records with their sources, its tests and measurements |
| `published/` | Fifteen published analyses, chosen by a rule fixed in advance. Nothing here says that any of their results is wrong: the planted records are not in their data |
| `*.py` | `run_models.py` asks the models, `score.py` scores, `summarise.py` prints the tables |

Scripts written by models run only inside `sandbox.sh`. Do the same if you rerun them.

A coding assistant (Claude Code) helped run the pilot and wrote most of the code. All the people are invented.

## Licence

Code: Apache-2.0 (`LICENSE`). Records, model replies, scores and text: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

Ebenezer Tarubinga, 2026.
