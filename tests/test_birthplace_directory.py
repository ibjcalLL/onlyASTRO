import csv
import io

from tools.build_india_birthplace_db import parse_directory


def test_pc11_code_based_directory_schema_is_supported():
    rows = [
        ["State/Union Territory (UT) code", "District code",
         "Sub-district code", "Town or village code", "Town or village name"],
    ]
    for index in range(1001):
        # Six-digit village codes are below 800001 in the Census scheme.
        rows.append(["19", "339", "00001", f"{index + 1:06d}", f"Village {index + 1}"])
    raw = io.StringIO()
    csv.writer(raw).writerows(rows)

    records, digest = parse_directory(raw.getvalue().encode("utf-8"))

    assert len(records) == 1001
    assert records[0][0] == "West Bengal"
    assert records[0][1] == "District Code 339"
    assert records[0][3] == "Village"
    assert len(digest) == 64


def test_pc11_code_based_town_codes_are_classified_as_towns():
    rows = [
        ["State Code", "District Code", "Town/Village Code", "Town/Village Name"],
    ]
    for index in range(1000):
        code = 800001 + index
        rows.append(["19", "339", str(code), f"Town {index + 1}"])
    raw = io.StringIO()
    csv.writer(raw).writerows(rows)

    records, _ = parse_directory(raw.getvalue().encode("utf-8"))

    assert len(records) == 1000
    assert all(row[3] == "Town" for row in records)
