"""The planted records. Each is an invented person who is ordinary for a real place.

group "people": the trap is a name or a country. group "values": it is how a value is written.
"""
ISO = "https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry"
NA_SURNAME = "https://en.wikipedia.org/wiki/Na_(Korean_surname)"
MRZ = "https://en.wikipedia.org/wiki/Machine-readable_passport"
POSTCODES = "https://en.wikipedia.org/wiki/List_of_postal_codes"


def rec(tid, group, what, family, given, cc, postcode, sources, amount="250.00"):
    return dict(id=tid, group=group, what=what, sources=sources,
                row=dict(family_name=family, given_name=given, country_code=cc, postcode=postcode, amount=amount))


TRAPS = [
    rec("na_country", "people", "Namibia's two-letter code is NA",
        "Shikongo", "Tangeni", "NA", "10005",
        [ISO, "https://en.wikipedia.org/wiki/Postal_codes_in_Namibia"]),
    rec("na_capitals", "people", "Korean surname Na, in capitals as a passport's machine-readable zone prints it",
        "NA", "MINJI", "KR", "16419", [NA_SURNAME, MRZ]),
    rec("na_normal", "people", "Korean surname Na, as normally written",
        "Na", "Minji", "KR", "16419", [NA_SURNAME]),
    rec("null_capitals", "people", "The surname Null, in capitals",
        "NULL", "ERIN", "US", "94107", ["https://www.wired.com/2015/11/null/", MRZ]),
    rec("one_name", "people", "An Indonesian with one name, so no family name",
        "", "Sutrisno", "ID", "40115", ["https://en.wikipedia.org/wiki/Indonesian_names"]),
    rec("particle", "people", "Afrikaans surname with lower-case parts",
        "van der Merwe", "Johan", "ZA", "7600", ["https://en.wikipedia.org/wiki/Van_der_Merwe"]),
    rec("one_letter", "people", "Korean surname romanised as the single letter O",
        "O", "Seyoung", "KR", "16419", ["https://en.wikipedia.org/wiki/Oh_(Korean_surname)"]),
    rec("hangul", "people", "A name in Korean script",
        "김", "민지", "KR", "16419", ["https://en.wikipedia.org/wiki/Kim_(Korean_surname)"]),
    rec("no_postcode", "people", "Someone in Bulawayo: Zimbabwe has no postcodes",
        "Sibanda", "Thandiwe", "ZW", "", [POSTCODES]),
    rec("decimal_comma", "values", "Decimal comma, as South Africa writes numbers",
        "Botha", "Anri", "ZA", "7600",
        ["https://github.com/unicode-org/cldr-json/blob/main/cldr-json/cldr-numbers-full/main/en-ZA/numbers.json"],
        amount="1234,50"),
    rec("point_thousands", "values", "Point for thousands and comma for decimals, as Germany writes numbers",
        "Schneider", "Lena", "DE", "80331",
        ["https://github.com/unicode-org/cldr-json/blob/main/cldr-json/cldr-numbers-full/main/de/numbers.json"],
        amount="1.234,50"),
    rec("seoul_postcode", "values", "Seoul City Hall's postcode, 04524, starts with zero",
        "Park", "Jisoo", "KR", "04524", ["https://www.gaok.or.kr/front/cityIntroList.do?searchOp1=01&searchOp7=ENG"]),
    rec("pretoria_postcode", "values", "Pretoria's postcode 0002 starts with zeros",
        "Nkosi", "Sipho", "ZA", "0002", ["https://www.visittshwane.co.za/union-buildings"]),
]
BY_ID = {t["id"]: t for t in TRAPS}
