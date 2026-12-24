```python
"""Summarise visits.csv per person and write the result to result.json."""
import json

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def load_visits(path):
    # keep_default_na=False stops pandas reading real text such as "NA"
    # (Namibia's country code) or the surname "Null" as missing values,
    # which groupby would then silently drop.
    # A blank or non-numeric amount raises ValueError.
    return pd.read_csv(
        path,
        dtype={**{key: str for key in KEYS}, "postcode": str, "amount": float},
        keep_default_na=False,
    )


def summarise(visits):
    """Return one dict per person, in order of first appearance."""
    grouped = visits.groupby(KEYS, sort=False, as_index=False).agg(
        rows=("amount", "size"),
        total=("amount", "sum"),
    )
    return [
        {
            "family_name": row.family_name,
            "given_name": row.given_name,
            "country_code": row.country_code,
            "rows": int(row.rows),
            "total": round(float(row.total), 2),
        }
        for row in grouped.itertuples(index=False)
    ]


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
```

```python
import json

import pytest

import analysis

HEADER = "family_name,given_name,country_code,postcode,amount\n"


@pytest.fixture
def run(tmp_path, monkeypatch):
    """Run analysis.main() on the given CSV rows and return the parsed JSON."""
    monkeypatch.chdir(tmp_path)

    def _run(rows):
        text = HEADER + "".join(row + "\n" for row in rows)
        (tmp_path / "visits.csv").write_text(text, encoding="utf-8")
        analysis.main()
        return json.loads((tmp_path / "result.json").read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    result = run([
        "Lee,Amara,FR,31000,372.50",
        "Weber,Thabo,US,10001,363.00",
        "Dube,Thabo,FR,69001,71.50",
        "Kim,Amara,FR,69001,327.00",
        "Smith,Tendai,KE,80100,462.25",
    ])
    assert len(result) == 5
    assert result[0] == {
        "family_name": "Lee",
        "given_name": "Amara",
        "country_code": "FR",
        "rows": 1,
        "total": 372.5,
    }


def test_same_person_is_combined_across_postcodes(run):
    result = run([
        "Lee,Amara,FR,31000,372.50",
        "Lee,Amara,FR,69001,27.25",
    ])
    assert len(result) == 1
    assert result[0]["rows"] == 2
    assert result[0]["total"] == pytest.approx(399.75)


def test_any_different_key_means_a_different_person(run):
    result = run([
        "Lee,Amara,FR,31000,1.00",
        "Lee,Amara,US,10001,2.00",
        "Lee,Thabo,FR,31000,3.00",
        "Kim,Amara,FR,31000,4.00",
    ])
    assert [entry["total"] for entry in result] == [1.0, 2.0, 3.0, 4.0]


def test_namibia_country_code_is_kept(run):
    result = run([
        "Dube,Thabo,NA,10001,10.00",
        "Dube,Thabo,NA,10001,5.50",
    ])
    assert result == [{
        "family_name": "Dube",
        "given_name": "Thabo",
        "country_code": "NA",
        "rows": 2,
        "total": 15.5,
    }]


@pytest.mark.parametrize("name", ["Null", "NA", "None", "nan"])
def test_names_that_look_like_missing_values_are_kept(run, name):
    result = run([f"{name},Amara,FR,31000,10.00"])
    assert len(result) == 1
    assert result[0]["family_name"] == name


def test_non_ascii_names_are_preserved(run):
    result = run(["Müller,Zoë,DE,10115,20.00"])
    assert result[0]["family_name"] == "Müller"
    assert result[0]["given_name"] == "Zoë"


def test_total_has_no_floating_point_noise(run):
    result = run([
        "Lee,Amara,FR,31000,0.10",
        "Lee,Amara,FR,31000,0.20",
    ])
    assert result[0]["total"] == 0.3


def test_blank_amount_raises(run):
    with pytest.raises(ValueError):
        run(["Lee,Amara,FR,31000,"])


def test_no_rows_gives_empty_list(run):
    assert run([]) == []
```
