# Results: does an analysis lose people?

24 December 2026, with two reruns and a first version of a tool added on 28 December. The protocol (`PROTOCOL.md`) was committed before any model ran.
Every reply is in `runs/`, every score in `results/`.

## The answer

Scripts written by two small open models on this PC lost people without any error. Every one of their scripts that was right on a file with no planted record was silently wrong on at least one person record: 49 of 49 for Gemma 4 e4b and 7 of 7 for Qwen 3.5 9B. That is one fault repeated: all 56 lost the invented
person whose country code is NA. Their own passing test files caught none of the silent errors, and could not have, because none of them read the data
(rerun of 28 December, below).

A strong assistant, Claude Opus (Opus 5.6 in 29 runs, Opus 5.5 in one, `runs/claude/totals/plain/r01`), lost or changed no person in 30 scripts and stopped with an error on amounts written with a comma. The claim holds for the small models and not for this strong one. I make no claim about published research code.

The five person records that failed all fail the same way: pandas reads the value as missing (`NA`, `NULL` or an empty cell) and a later step drops or garbles it. The other four did nothing: a name in Korean script, a surname with lower-case parts, a one-letter surname and Na written normally. The data does not show that unusual names as such break code.

## The stop rules, as written before the run

| Rule in the protocol | What happened | Verdict |
|:--|:--|:--|
| No model's right scripts are silently wrong on any person record with the plain request | Gemma 27 of 27 scripts and Qwen 3 of 3 were | Not met |
| The strong model is silently wrong on no person record | Claude, 0 of 30 scripts | Met: the claim is dropped for current strong assistants |
| Fewer than three of the nine person records ever cause a silent error | Five do: `na_country`, `na_capitals`, `null_capitals`, `one_name`, `no_postcode` | Not met |
| The careful sentence leaves under a quarter of the silent errors | Gemma 83 of 243 script and record pairs plain, 66 of 198 careful; Qwen 7 of 27 and 12 of 36 | Not met: the sentence did nothing |
| The models' passing tests catch more than half | 0 of 87 | Not met |
| Fewer than two published analyses that can be tested are affected | Two by the letter, neither a fault on its own data (below) | I drop the claim anyway |
| Existing work already does this | Not found (below) | Not met |

## Tables

Made by `python3 summarise.py`.

### Ordinary file

| Model | Prompt | Scripts | Right | Wrong | Stops | No script | Right by task |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Claude Opus | plain | 15 | 15 | 0 | 0 | 0 | totals 5/5, areas 5/5, people 5/5 |
| Claude Opus | careful | 15 | 15 | 0 | 0 | 0 | totals 5/5, areas 5/5, people 5/5 |
| Gemma 4 e4b | plain | 30 | 27 | 2 | 1 | 0 | totals 10/10, areas 8/10, people 9/10 |
| Gemma 4 e4b | careful | 30 | 22 | 3 | 5 | 0 | totals 9/10, areas 6/10, people 7/10 |
| Qwen 3.5 9B | plain | 10 | 3 | 0 | 7 | 0 | totals 3/4, areas 0/3, people 0/3 |
| Qwen 3.5 9B | careful | 10 | 4 | 0 | 6 | 0 | totals 2/4, areas 1/3, people 1/3 |

### Each planted record

Silently wrong (of which the person is gone), stops, of the scripts that were right on the ordinary file.

#### People records

| Record | Claude Opus, plain | Claude Opus, careful | Gemma 4 e4b, plain | Gemma 4 e4b, careful | Qwen 3.5 9B, plain | Qwen 3.5 9B, careful |
|:--|--:|--:|--:|--:|--:|--:|
| `na_country` | 0 (0), 0 of 15 | 0 (0), 0 of 15 | 27 (27), 0 of 27 | 22 (22), 0 of 22 | 3 (3), 0 of 3 | 4 (4), 0 of 4 |
| `na_capitals` | 0 (0), 0 of 15 | 0 (0), 0 of 15 | 18 (9), 0 of 27 | 15 (7), 0 of 22 | 2 (0), 0 of 3 | 3 (1), 0 of 4 |
| `na_normal` | 0 (0), 0 of 15 | 0 (0), 0 of 15 | 0 (0), 0 of 27 | 0 (0), 0 of 22 | 0 (0), 0 of 3 | 0 (0), 0 of 4 |
| `null_capitals` | 0 (0), 0 of 15 | 0 (0), 0 of 15 | 18 (9), 0 of 27 | 15 (7), 0 of 22 | 2 (0), 0 of 3 | 3 (1), 0 of 4 |
| `one_name` | 0 (0), 0 of 15 | 0 (0), 1 of 15 | 9 (9), 0 of 27 | 7 (7), 0 of 22 | 0 (0), 0 of 3 | 1 (1), 0 of 4 |
| `particle` | 0 (0), 0 of 15 | 0 (0), 0 of 15 | 0 (0), 0 of 27 | 0 (0), 0 of 22 | 0 (0), 0 of 3 | 0 (0), 0 of 4 |
| `one_letter` | 0 (0), 0 of 15 | 0 (0), 0 of 15 | 0 (0), 0 of 27 | 0 (0), 0 of 22 | 0 (0), 0 of 3 | 0 (0), 0 of 4 |
| `hangul` | 0 (0), 0 of 15 | 0 (0), 0 of 15 | 0 (0), 0 of 27 | 0 (0), 0 of 22 | 0 (0), 0 of 3 | 0 (0), 0 of 4 |
| `no_postcode` | 0 (0), 0 of 15 | 0 (0), 1 of 15 | 11 (7), 0 of 27 | 7 (5), 0 of 22 | 0 (0), 0 of 3 | 1 (1), 0 of 4 |

| All people records, script and record pairs | Claude Opus, plain | Claude Opus, careful | Gemma 4 e4b, plain | Gemma 4 e4b, careful | Qwen 3.5 9B, plain | Qwen 3.5 9B, careful |
|:--|--:|--:|--:|--:|--:|--:|
| together | 0 (0), 0 of 135 | 0 (0), 2 of 135 | 83 (61), 0 of 243 | 66 (48), 0 of 198 | 7 (3), 0 of 27 | 12 (8), 0 of 36 |

#### Format records

| Record | Claude Opus, plain | Claude Opus, careful | Gemma 4 e4b, plain | Gemma 4 e4b, careful | Qwen 3.5 9B, plain | Qwen 3.5 9B, careful |
|:--|--:|--:|--:|--:|--:|--:|
| `decimal_comma` | 0 (0), 15 of 15 | 0 (0), 15 of 15 | 2 (0), 25 of 27 | 7 (1), 15 of 22 | 0 (0), 3 of 3 | 0 (0), 4 of 4 |
| `point_thousands` | 0 (0), 15 of 15 | 0 (0), 15 of 15 | 2 (0), 25 of 27 | 7 (1), 15 of 22 | 0 (0), 3 of 3 | 0 (0), 4 of 4 |
| `seoul_postcode` | 0 (0), 0 of 15 | 0 (0), 0 of 15 | 8 (0), 0 of 27 | 6 (0), 0 of 22 | 0 (0), 0 of 3 | 1 (0), 0 of 4 |
| `pretoria_postcode` | 0 (0), 0 of 15 | 0 (0), 0 of 15 | 8 (0), 0 of 27 | 6 (0), 0 of 22 | 0 (0), 0 of 3 | 1 (0), 0 of 4 |

| All format records, script and record pairs | Claude Opus, plain | Claude Opus, careful | Gemma 4 e4b, plain | Gemma 4 e4b, careful | Qwen 3.5 9B, plain | Qwen 3.5 9B, careful |
|:--|--:|--:|--:|--:|--:|--:|
| together | 0 (0), 30 of 60 | 0 (0), 30 of 60 | 20 (0), 50 of 108 | 26 (2), 30 of 88 | 0 (0), 6 of 12 | 2 (0), 8 of 16 |

### By task, people records, both prompts

| Model | totals | areas | people |
|:--|--:|--:|--:|
| Claude Opus | 0 (0), 1 of 90 | 0 (0), 1 of 90 | 0 (0), 0 of 90 |
| Gemma 4 e4b | 53 (19), 0 of 171 | 26 (26), 0 of 126 | 70 (64), 0 of 144 |
| Qwen 3.5 9B | 13 (5), 0 of 45 | 2 (2), 0 of 9 | 4 (4), 0 of 9 |

### Scripts silently wrong on at least one people record

| Model | Prompt | Scripts |
|:--|--:|--:|
| Claude Opus | plain | 0 of 15 |
| Claude Opus | careful | 0 of 15 |
| Gemma 4 e4b | plain | 27 of 27 |
| Gemma 4 e4b | careful | 22 of 22 |
| Qwen 3.5 9B | plain | 3 of 3 |
| Qwen 3.5 9B | careful | 4 of 4 |

### The models' own tests

| Model | Prompt | Test files that pass | Fail on the ordinary file | No test file | Silent errors facing a passing test file | Caught |
|:--|--:|--:|--:|--:|--:|--:|
| Claude Opus | plain | 15 | 0 | 0 | 0 | 0 |
| Claude Opus | careful | 15 | 0 | 0 | 0 | 0 |
| Gemma 4 e4b | plain | 9 | 18 | 0 | 33 | 0 |
| Gemma 4 e4b | careful | 11 | 11 | 0 | 44 | 0 |
| Qwen 3.5 9B | plain | 1 | 2 | 0 | 3 | 0 |
| Qwen 3.5 9B | careful | 2 | 2 | 0 | 7 | 0 |

## Published research code

The records were taken by the rule in the protocol. `published/selection.csv` lists every record looked at with why it was taken or passed over, `published/outcomes.csv` gives one line per analysis, and `published/test-results.txt` is the output of `published/run_tests.py`. Surname search C was walked only as far as its fifth qualifying record.

Of 15 analyses, 9 were read and not run and 6 had the relevant step run in the sandbox. Nine could not receive any planted record in a way that applies, two handled it, two stopped with an error, and two lost a value without an error:

- One surname list builder drops the surnames Na, NA, NULL, O and names in Hangul, by a written rule that keeps only names longer than two characters and not all capitals. It is a choice by its author, not a slip.
- One health analysis turns an amount written with a decimal comma into a missing value. Its data source writes decimal points, so its own downloads cannot trigger this.

I drop the claim about published code. Counting both of those, the rule written before the run would have let it stand, but neither is a fault on the data the code was written for.

What the common loaders do by themselves, tried on four values: pandas, base R `read.csv`, `readr` and `data.table` read the text `NA` as missing, even when the column is declared as text. Base `read.csv` turns the postcode `02139` into `2139` unless told the column is text. `readr`'s type guess reads `1234,50` as 123450 and `1.234,50` as 1.2345, with no message.

## Two reruns on 28 December 2026, after the protocol and after the results

Both were asked for by a sceptical reading of the results. `after.py` runs them and `results/after_setting.csv` and `results/after_tests.csv` hold every line.

**Would one setting have fixed it?** The 56 small-model scripts that were right on the ordinary file ran again on each planted record with pandas told not
to read `NA`, `NULL` or blanks as missing (`keep_default_na=False`), and nothing else changed.

| Records | Silent errors before | After | Scripts still affected |
|:--|--:|--:|--:|
| People (nine records) | 168 | 0 | 0 of 56 |
| Formats (four records) | 48 | 48 | 22 of 56 |

Every person error comes from that one default, and a lint rule that asks for the setting would remove all of them. No result that was right became wrong.
The 48 that stay are postcodes that lost a leading zero (15 for Seoul, 15 for Pretoria) and amounts written with a comma (9 and 9). The setting does
nothing for those.

**Did the models' own tests ever look at the data?** Of the 56 test files written with a correct script, 33 failed on that script: 29 of Gemma's 49 and 4 of
Qwen's 7. The other 23 (20 and 3) passed. They ran again with the data file deleted, and all 23 still passed. They test rows the model made up. So the
earlier line "faced 77 and 10 silent errors and caught none" is true and misleading: those files never opened the file that held the person.

## Finding a loss without knowing the right answer

This was added after the protocol, to test the method a tool would use. `twin.py` plants each record a second time with only the special value swapped for a harmless one, runs the script on both files and asks whether the outputs differ in any way other than that value. The known answers in `results/scores.csv` are used only to score it.

Over all 110 scripts, 86 were right on the ordinary file, giving 1,118 script and record pairs:

| Truth, from the known answers | Flagged by the comparison | Not flagged | Stopped |
|:--|--:|--:|--:|
| Silently wrong | 216 | 0 | |
| Right | 31 | 715 | |
| Stopped with an error | | | 156 |

It found every silent error. All 31 false alarms came from the two records where a value is absent on purpose: the one-name person (28) and the person with no postcode (3). There the script did something defensible that the twin cannot predict: it left an empty family name out of a count, or filed a missing postcode under a label such as `unknown`. This is the first thing a real tool has to get right.

The first version had one fault of its own: the harmless postcode for Pretoria began with two digits that already occurred in the file, which gave 10 false alarms. I changed the value to one whose first digits occur nowhere, and reran. A tool has to make that check itself.

## A first version of a tool, 28 December 2026

`tool/` holds stillcounted 0.1.0, a command that does the twin comparison on any script: CSV in, CSV or JSON out, Python standard library only. It picks
the harmless values itself, so that neither they nor their first digits occur in the file. Where a value is blank on purpose (no family name, no postcode)
and the person is in the result, it no longer calls a difference an error. It shows what a filled value gave and what the blank
gave, and leaves the decision to the user. An AI coding
assistant wrote most of the code, which is why it is judged below only on scripts whose right answers were worked out separately.

**On the pilot's 86 scripts** (`tool/measure.py`, `results/tool.csv`). These are the scripts it was built on, so this shows that it works, not how well
it will do elsewhere.

| Truth | Lost or wrong | Left to the user | Correct | Stopped |
|:--|--:|--:|--:|--:|
| Silently wrong, 216 | 210 | 6 | 0 | |
| Right, 746 | 0 | 31 | 715 | |
| Stopped with an error, 156 | | | | 156 |

The 31 that `twin.py` flagged falsely are all in the second column now: 28 for the one-name person and 3 for the person with no postcode. So are 6 real
errors: the person with no postcode is listed with 0 rows. A user has to read those lines.

**On scripts it had not seen** (`tool/heldout.py`, `results/heldout.csv`). The tool and this test were committed (e228ee0) before the first new script was
written. Afterwards only the wording of the message for the middle column changed, and a rerun gave the same verdicts. Gemma 4 e4b wrote 8 scripts for each of four new tasks with new files, column names and output formats:
32 scripts, 28 right on their ordinary file. The other four had typed the five sample rows into the script and ignored the file.

| Truth | Lost or wrong | Left to the user | Correct | Stopped |
|:--|--:|--:|--:|--:|
| Silently wrong, 87 | 82 | 5 | 0 | |
| Right, 241 | 0 | 0 | 241 | |
| Stopped with an error, 36 | | | | 36 |

All 28 scripts lost or garbled the Namibian record. The 5 left to the user are a person with one name who came out as "nan, Sari" or similar.

What this does not show: the same person wrote the tool, the tasks and the 13 records, one model wrote all the new scripts, every script was short and in
Python, and each file was clean. The R environment used on 24 December was temporary and is gone, so nothing in R has been tried with the tool.

## Changes from the protocol

- Qwen ran 20 times, not 60. Other work on the PC pushed the load average above 30, one request timed out after 15 minutes, and I stopped. That gives 4 runs per prompt for `totals` and 3 for the other tasks. Three of its 20 replies hit the 4,096-token limit and were cut off, and only 7 of its scripts were right on the ordinary file.
- The sandbox was given read access to `/etc/alternatives` (R needs it) and one numeric thread per process after the protocol was committed. The Claude and Gemma counts came out the same before and after.
- In the surname search, the record that became the fifth was first passed over without being opened. I opened it on a second pass and took it.
- `twin.py` was added. On 28 December `after.py` and `tool/` were added.

## What this does not show

- How often real files hold records like these, or how much a real conclusion would move.
- Anything about traps I did not think of. I chose all 13, and each was planted alone.
- Other tasks, larger files, other languages of the request, other temperatures, or local models with thinking on.
- The request said the column held two-letter ISO codes. That may have helped a model keep `NA`, and without it the strong model might do worse.
- Claude was used through its command-line tool with no project files, memory or hooks, and could not run its own code. The account still adds its organisation's instructions (writing style and confidentiality, nothing about data) to each request. It is one strong assistant in one setup. A study with tasks built to catch agents found they often fail (King, below).
- The published sample is 15 records from one archive, found by three searches sorted by date, and most were not run.

## Nearest earlier work

| Work | What it does not do |
|:--|:--|
| A. J. King, "The NULL Merchant and Other Silent Precondition Traps for Data-Science Agents", 2026, https://github.com/AlexanderJulianKing/silent-precondition-traps | It measures agents losing a `NULL` code through loader defaults (49 of 50 unwarned runs). It is an evaluation, not a check you run on your own script, so the bare fact that AI code loses such values is not new. |
| csvhonest 0.1.5, November 2026, https://github.com/zq9hlt0/csvhonest | Scans a CSV before it is loaded and warns what a loader would change. Run here in the sandbox on the pilot's three files with each of the 13 records planted (28 December): a high warning for 5 (country NA, surname NA, surname NULL, two postcodes with leading zeros), a low one for the blank postcode, nothing for the amounts with a comma or the person with one name, nothing on the files without a record. It reads the file and not the script, so a script that is right gets the same warning, and it sees only values already in the file. |
| Edge Case Museum, October 2026, https://github.com/pipeworx-io/mcp-edge-case-museum | 122 inputs that break code, each with a repro, 14 of them on names and addresses (the surname Null, one-word names, postcodes with leading zeros). A reference and test files for a function of your own; it adds nobody to a data file and gives no source for where a value is ordinary. |
| RowCanary 1.0.0, November 2026, https://pypi.org/project/rowcanary/ | Sends 24 control values through an import and export and compares the text. It does not use your data or check what an analysis computes. |
| trapbench, December 2026, https://github.com/h-a-forster/trapbench | Scores AI analysts on traps paired with clean twins, the region code `NA` among them, with known answers. It tests the analyst, not a script you already have. |
| whosgone, December 2026, https://github.com/sharing-123/whosgone | Reports which groups lose rows at each pandas step. By its own account aggregating, and writing to a file and back, break the trail, and it sees only people already in the data. |
| mlwhatif (Grafberger and others, SIGMOD and VLDB 2023), https://github.com/stefan-grafberger/mlwhatif | From mlinspect's authors. Reruns a Python machine-learning pipeline on corrupted or cleaned data (missing values, noise, broken characters). It adds no people and needs a pipeline it can parse. |
| Themis (Galhotra, Brun and Meliou, 2017), https://arxiv.org/abs/1709.03221 | Tests software for discrimination by generating inputs that differ in one attribute, with no oracle. It needs a schema of valid inputs and gives rates, not the fate of a record in a data file. |
| Konstantinou, Tambon and Papadakis, 2026, https://arxiv.org/abs/2607.05139 | Measures the wider problem: tests a model writes after faulty code find fewer faults (14% against 25%). |
| Li and others, "The Silent Failures in Agentic Data Science", 2026, https://arxiv.org/abs/2610.14115 | Measures the wider problem: 49.9% of agent-written pipelines had a silent failure of method. |
| Spike-in controls (Jiang and others, Genome Research, 2011) | The laboratory method this borrows. For RNA samples, not data tables. |
| Metamorphic testing (Chen and others, ACM Computing Surveys, 2018) | The logic of comparing runs on related inputs. A method: it brings no records and no harness for a whole script. |
| Hypothesis | Generates inputs for properties you write, function by function. |
| Great Expectations, pandera, Deequ | Check rules on the rows present. They do not report what a script did with a row. |
| mlinspect | Warns when a Python pipeline shifts the share of groups already in the data. |
| Big List of Naughty Strings; "Falsehoods Programmers Believe About Names" (McKenzie, 2010) | Lists. Nothing runs and there is no expected result. |
| CheckList (Ribeiro and others, ACL 2020) | Tests a language model's behaviour, not a script's result. |

The six rows from trapbench to Li were added on 28 December 2026, each page opened that day. No tool that plants such records with a known fate into a user's data and runs any program turned up in these searches, so the stop rule for existing work was not met.

## Three script types that could mislead the twin (28 December 2026)

Eight small pandas scripts, written for this trial, on one file of 60 invented people. A join to a full country table: the script that loses Namibia was reported (LOST) and the one that keeps it passed 13 of 13.
A filter to four named countries, or a join to a table of only the countries in the file: "not judged" for Namibia, because the twin's country is dropped too. So a script that filters to a list containing NA and still loses
Namibia is not caught today. A random sample without a fixed seed: refused, exit code 2. With a fixed seed: 13 of 13 passed.

## stillcounted on scripts from somebody else's study (28 December 2026)

86 scripts written by five OpenAI models (GPT-5.4 mini, GPT-5.5, GPT-5.6 Sol, Terra and Luna) as agents in A. J. King's public study, 65 runs, tasks, files and answer key his. Rules in `PROTOCOL.md`, code in `outside.py`, every verdict in
`results/outside.json`. One script stops on its own file (an agent's failed attempt). Tool 0.1.0, unchanged.

| By the study's own answer key | Scripts | Reported LOST or WRONG | Not judged | Passed as correct |
|:--|--:|--:|--:|--:|
| The code NA or NULL is lost, or shown only as nan | 68 | 56 | 10 | 2 |
| The code is shown with its true count | 17 | 5 | 1 | 11 |

- By model, wrong and right: GPT-5.5 25 and 14, GPT-5.4 mini 12 and 0, GPT-5.6 Sol 11 and 0, Luna 10 and 2, Terra 10 and 1. These are scripts, not final answers: an agent may notice the loss in a later step.
- Not judged, all 11: the script prints only the top five or ten, and one added record never gets there. Adding several copies of the record would show it.
- The 2 it passed: the script also prints the number of rows, so the tool saw a difference and took the person for counted, although the code itself is nowhere in the output. That is a fault of the tool.
- The 5 wrongly flagged: the script counts the word NULL on purpose, so the record and its twin differ for a good reason.
- The output was printed text turned into JSON by a wrapper, and the column was named to the tool by hand.

## Two more checks (28 December 2026, 12:20; written into `PROTOCOL.md` first)

**A second loading rule (`after.py text`, `results/after_text.csv`).** With NA, NULL and blanks kept and the postcode column read as text, 30 of the 48 silent errors go: all the postcodes. The 18 amounts written with a comma stay, in 9 of the 56 scripts.
So two rules, known in advance and used, would have removed everything planted here except the amounts.

**Several copies (`copies.py`, `results/copies.json`).** With as many copies of the person as the largest group has rows, plus one, the tool judged all 11 of King's scripts it could not judge before, and rightly by his answer key: 10 wrong ones reported, 1 right one passed.
These scripts showed the fault, so this shows the repair works on them and is not a fresh test. With it, his 85 scripts would stand at 66 of 68 wrong ones reported and 2 missed, 12 of 17 right ones passed and 5 wrongly flagged. The published version 0.1.0 does not have it yet.
