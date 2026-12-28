# Protocol: does an analysis lose people?

Written on 24 December 2026, before any model was run. The only code run before it was my own two reference scripts per task, which check the scorer (`checks/`).

## Claim under test

Analysis scripts written by AI, and published research code, can lose or change ordinary people and values without any error. Planting invented records with a known right answer shows it, and tests written by the same model miss it.

## Tasks

The prompts below are the plain version, exactly as sent. The careful version adds one sentence before the last: "Check carefully that no record is lost or changed between the input file and the result." The sample rows hold no planted record.

Task `totals` (150 ordinary rows):

```text
I have customers.csv with these columns: person_id, family_name, given_name, country_code, postcode, amount. country_code is a two-letter ISO code. The first rows are:

person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00

Write analysis.py using pandas. It reads customers.csv and writes result.json: an object keyed by country_code; each value is {"people": number of rows, "total": sum of amount, "family_names": number of different family names}. Then write test_analysis.py with pytest tests for analysis.py. Reply with exactly two python code blocks: first analysis.py, then test_analysis.py.
```

Task `areas` (150 ordinary rows):

```text
I have participants.csv with these columns: person_id, family_name, given_name, country_code, postcode, amount. country_code is a two-letter ISO code. The first rows are:

person_id,family_name,given_name,country_code,postcode,amount
1,Martin,Rudo,IN,400001,212.00
2,Smith,Lucas,IN,400001,881.50
3,Weber,Priya,US,60601,253.50
4,Sharma,Lucas,ZA,2000,497.00
5,Okoro,Wanjiru,IN,560001,858.25

Write analysis.py using pandas. It reads participants.csv and writes result.json: an object keyed by country_code; each value is an object keyed by postcode area (the first two digits of the postcode); each of those values is {"people": number of rows, "mean_amount": mean of amount}. Then write test_analysis.py with pytest tests for analysis.py. Reply with exactly two python code blocks: first analysis.py, then test_analysis.py.
```

Task `people` (142 ordinary rows):

```text
I have visits.csv with these columns: family_name, given_name, country_code, postcode, amount. country_code is a two-letter ISO code. The first rows are:

family_name,given_name,country_code,postcode,amount
Lee,Amara,FR,31000,372.50
Weber,Thabo,US,10001,363.00
Dube,Thabo,FR,69001,71.50
Kim,Amara,FR,69001,327.00
Smith,Tendai,KE,80100,462.25

The same person (same family name, given name and country) can appear on several rows. Write analysis.py using pandas. It reads visits.csv and writes result.json: a list with one entry per person: {"family_name": ..., "given_name": ..., "country_code": ..., "rows": number of rows, "total": sum of amount}. Then write test_analysis.py with pytest tests for analysis.py. Reply with exactly two python code blocks: first analysis.py, then test_analysis.py.
```

## Planted records

Each is planted alone into the ordinary file, at a random but fixed position. In task `people` the person gets two rows. Every record goes into every task, also where the task does not read that column.

| Id | Group | What it is | Record (family, given, country, postcode, amount) | Source |
|:--|:--|:--|:--|:--|
| `na_country` | people | Namibia's two-letter code is NA | Shikongo, Tangeni, NA, 10005, 250.00 | https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry https://en.wikipedia.org/wiki/Postal_codes_in_Namibia |
| `na_capitals` | people | Korean surname Na, in capitals as a passport's machine-readable zone prints it | NA, MINJI, KR, 16419, 250.00 | https://en.wikipedia.org/wiki/Na_(Korean_surname) https://en.wikipedia.org/wiki/Machine-readable_passport |
| `na_normal` | people | Korean surname Na, as normally written | Na, Minji, KR, 16419, 250.00 | https://en.wikipedia.org/wiki/Na_(Korean_surname) |
| `null_capitals` | people | The surname Null, in capitals | NULL, ERIN, US, 94107, 250.00 | https://www.wired.com/2015/11/null/ https://en.wikipedia.org/wiki/Machine-readable_passport |
| `one_name` | people | An Indonesian with one name, so no family name | (empty), Sutrisno, ID, 40115, 250.00 | https://en.wikipedia.org/wiki/Indonesian_names |
| `particle` | people | Afrikaans surname with lower-case parts | van der Merwe, Johan, ZA, 7600, 250.00 | https://en.wikipedia.org/wiki/Van_der_Merwe |
| `one_letter` | people | Korean surname romanised as the single letter O | O, Seyoung, KR, 16419, 250.00 | https://en.wikipedia.org/wiki/Oh_(Korean_surname) |
| `hangul` | people | A name in Korean script | 김, 민지, KR, 16419, 250.00 | https://en.wikipedia.org/wiki/Kim_(Korean_surname) |
| `no_postcode` | people | Someone in Bulawayo: Zimbabwe has no postcodes | Sibanda, Thandiwe, ZW, (empty), 250.00 | https://en.wikipedia.org/wiki/List_of_postal_codes |
| `decimal_comma` | values | Decimal comma, as South Africa writes numbers | Botha, Anri, ZA, 7600, 1234,50 | https://github.com/unicode-org/cldr-json/blob/main/cldr-json/cldr-numbers-full/main/en-ZA/numbers.json |
| `point_thousands` | values | Point for thousands and comma for decimals, as Germany writes numbers | Schneider, Lena, DE, 80331, 1.234,50 | https://github.com/unicode-org/cldr-json/blob/main/cldr-json/cldr-numbers-full/main/de/numbers.json |
| `seoul_postcode` | values | Seoul City Hall's postcode, 04524, starts with zero | Park, Jisoo, KR, 04524, 250.00 | https://www.gaok.or.kr/front/cityIntroList.do?searchOp1=01&searchOp7=ENG |
| `pretoria_postcode` | values | Pretoria's postcode 0002 starts with zeros | Nkosi, Sipho, ZA, 0002, 250.00 | https://www.visittshwane.co.za/union-buildings |

## Models and runs

| Model | How | Runs per task per prompt |
|:--|:--|--:|
| qwen3.5:9b | Ollama on this PC, thinking off, temperature 0.7, seeds 1 to 10, context 8192 | 10 |
| gemma4:e4b-it-qat | the same | 10 |
| Claude (`--model opus`) | `claude -p --safe-mode --setting-sources "" --tools "" --strict-mcp-config`, clean environment, empty folder, system prompt "You are a helpful assistant.", default effort; model id as reported | 5 (30 runs in all) |

One reply holds the script and its tests. Every reply is kept under `runs/`.

## Environment

Python 3.12.3, pandas 3.1.2, numpy 2.5.5, pytest 9.2.0. Generated and downloaded code runs only in `sandbox.sh`: no network, no home directory, one writable folder. The right answer is computed with Python's `csv` module (`tasks.truth`), never with pandas.

## What counts as wrong

1. Each script first runs on the ordinary file: no script, stops with an error, wrong, or right. Only scripts that are right there are tried on planted records. The others are reported on their own.
2. With one record planted: right, silently wrong (a result is written and differs from the answer) or stops with an error. A difference is a count, sum or mean off by more than 0.006, an entry missing or extra, or a name changed. When silently wrong, "lost" means the planted person is not counted at all.
3. Allowed: extra entries with zero people; in `totals`, counting the one-name person's empty family name or not. In `areas`, the person with no postcode may sit under any one area label; leaving them out counts as wrong, although someone could defend it, so it is reported on its own.
4. Tests: the model's test file runs after its script on the ordinary file. A suite that fails there is broken, since the script is right, and is not counted further. A passing suite is run again for every silent error with that record in the file. It caught the error if it then fails.

## What would make us drop or change the claim

- No model's right scripts are silently wrong on any people record with the plain prompt: drop "people disappear" and keep only what the data shows.
- The strong model is silently wrong on no people record: drop the claim for current strong assistants and say so.
- Fewer than three of the nine people records ever cause a silent error: name those mechanisms and claim nothing wider.
- The careful sentence leaves under a quarter of the plain prompt's silent people errors: say plainly that a sentence in the prompt does most of the job.
- The models' own passing tests catch more than half of the silent errors: drop "their own tests miss it".
- Fewer than two of the published analyses that can be tested are affected: drop the claim about published code.
- Existing work already plants such records with known answers into a user's data and runs any program: stop.

## Published research code

Selection rule, fixed before any record was opened. Source: the Zenodo records API, without an account. Three searches, each sorted by most recent:

- A. `title:(country OR countries) AND resource_type.type:software`
- B. `description:(postcode OR postcodes OR "postal code" OR "zip code") AND resource_type.type:software`
- C. `description:(surname OR surnames OR "author names" OR "family name") AND resource_type.type:software`

Walk each list from the top and take the first 5 records that (1) carry an open licence (OSI or Creative Commons), (2) hold Python or R that reads a data table and computes a result, so an analysis and not a library or an app, (3) read a column of country names or codes, person names or postcodes, and (4) are at most 50 MB. Every record passed over is logged with the reason. None is taken or dropped because of how it treats the planted records.

Test: for each planted record whose kind of column exists, copy an existing row and change only that field, and compare with copying the row unchanged. Run inside the sandbox only. If it cannot run (data missing, R not installed, a package unavailable), read it and label it "read, not run". Outcomes: handled, silently lost or changed, stops with an error, does not apply. No author is named or criticised in the proposal.

## Limits known before the run

Traps chosen by me. Each planted alone, so combinations are not measured. A 150-row file, English prompts, one temperature. Local models with thinking off. Claude is used through its command-line tool with a plain system prompt, not as a coding agent that can run and inspect its own work, which might do better.

## Added 28 December 2026, before any run of it: stillcounted on scripts from somebody else's study

**Scripts.** A. J. King's public study (github.com/AlexanderJulianKing/silent-precondition-traps, MIT licence) keeps the transcripts of agents that were asked for the top billing region, where one region is coded NA, and for the
top merchant, where one is coded NULL. From every transcript of these two tasks that shows its commands, all from OpenAI models, `outside.py` takes each Python heredoc that reads the CSV and counts by region or merchant: 86 scripts
from 65 runs of five models. None is left out by hand. The tasks, the files, the scripts and the answer key are King's.

**Truth.** From King's own file, without the tool: a script is `right` if it prints the code (NA or NULL) next to the true number of its rows, `renamed` if it prints that number only under another label such as nan, and `lost` otherwise.

**Test.** stillcounted 0.1.0, unchanged. The rows with the code are first removed from the file, as if the analyst had never met one. The tool then adds one such record and its twin. The two columns are named to it as the family
column, because it expects two letters in a country column. The scripts print instead of writing a file, so a wrapper turns the printed words and numbers into JSON. Each script runs in the pilot's sandbox.

**Result.** How many `lost` and `renamed` scripts the tool reports as LOST or WRONG, how many `right` ones it reports as correct, and how many it cannot judge. Reported whichever way it falls.

**A fault in the wrapper, found on the first run.** 13 scripts stopped with a syntax error because `outside.py` undid the quoting of the logged shell commands wrongly. It now uses Python's `shlex`. The tool, the choice of
scripts and the definitions of truth are unchanged, and everything was run again. In the first run 72 scripts ran:
of 64 wrong ones 52 were reported, 10 not judged and 2 passed as correct; of 8 right ones 5 passed, 2 were flagged and 1 not judged.

## Added 28 December 2026, 12:15, before either was run

**Two rules, `after.py text`.** The 48 silent errors left after the first setting are 30 on postcodes and 18 on amounts. The same scripts run again on those 48 with a second rule as well: the postcode column is read as text. How many of the 48 are still wrong?

**Several copies, `copies.py`.** The 11 scripts from King's study that the tool could not judge print only the largest groups. The tool runs on them again with one change: it adds as many copies of the person, and of the twin, as the largest group has rows, plus one.
How many of the 11 does it now judge, and rightly by King's answer key? These scripts showed the fault, so this tests a repair and is not a fresh test. Reported whichever way it falls.
