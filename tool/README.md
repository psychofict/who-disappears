# stillcounted

An analysis script can lose people without any error. `stillcounted` adds ordinary people to a copy of your data, runs your script, and tells you who was
lost or changed. You do not need to know the right answer.

Version 0.1.0, 28 December 2026. It is a first version: CSV in, CSV or JSON out, 13 people on the list. It is not on PyPI yet.

```
python3 -m stillcounted --input customers.csv --output result.json -- python analysis.py
```

Everything after `--` is the command you already run. It needs Python 3.10 or later and no other package. The script can be in any language, because the tool
only reads and writes files.

## What it does

For each person on its list, for example someone in Namibia, whose country code is NA, the tool makes two copies of your folder. In one it adds that person
to the data. In the other it adds a twin: the same row, with only the special value replaced by a plain one that occurs nowhere in your file. It runs your
command on both and compares the results. If the script treats both alike, the results differ only where that value is written.

| It says | Meaning |
|:--|:--|
| LOST | No error, and the person is not in the result |
| WRONG | No error, and the person or someone else came out differently from the twin |
| FOR YOU TO DECIDE | The value is blank on purpose (one name only, or no postcode). The person is in the result, but the blank changed something. The line shows what, and it can be a real error, such as a count of 0 |
| stopped with an error | Safe: nobody goes missing unnoticed |
| not judged | The tool says why, for example your file has no postcode column |
| counted correctly | No difference beyond the value itself |

It exits with 1 when someone was lost or changed, 2 when it cannot check your script at all, and 0 otherwise, so it can run inside a test suite.

## What it cannot do

- It runs your command, so only use it on code you would run anyway. It works on a copy of the folder. A script that writes to a fixed path outside the
  folder will still write there; if that is your own output file, the tool notices and refuses to report.
- It needs the same result from the same input. Two different results from two runs, and it refuses.
- It finds columns by their names (surname, country, postcode and so on). Use `--column country=pays` to name one yourself.
- One person is added at a time, once, using an existing row for the other columns.
- It has nothing useful to say about charts, fitted models or results where one more ordinary person changes nothing.
- A clean report covers the people on the list and nobody else.

## Tests

`python3 -m unittest -q tests.test_stillcounted` from this folder. `measure.py` and `heldout.py` measure it on scripts with known answers;
the numbers are in `../RESULTS.md`.

The list is `stillcounted/records.json`. Each entry has a public source. All the people are invented.
