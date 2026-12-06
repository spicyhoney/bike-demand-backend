from io import StringIO

import pytest

from bike_demand.process import analyze_rentals

HEADER = "dteday,workingday,weathersit,cnt\n"


def test_group_means_and_exact_records():
    result = analyze_rentals(
        StringIO(
            HEADER
            + "2025-04-04,1,1,2\n"
            + "2025-04-01,1,1,1\n"
            + "2025-04-02,1,1,1\n"
            + "2025-04-05,0,1,0\n"
        )
    )
    assert result["start_date"] == "2025-04-01"
    assert result["end_date"] == "2025-04-05"
    assert result["days"] == 4
    assert result["total_rentals"] == 4
    assert result["average_rentals"] == pytest.approx(1.0, rel=1e-9, abs=1e-9)
    assert result["records"] == [
        {"date": "2025-04-01", "working_day": True, "weather_code": 1, "rentals": 1},
        {"date": "2025-04-02", "working_day": True, "weather_code": 1, "rentals": 1},
        {"date": "2025-04-04", "working_day": True, "weather_code": 1, "rentals": 2},
        {"date": "2025-04-05", "working_day": False, "weather_code": 1, "rentals": 0},
    ]
    expected_order = [(code, working) for code in range(1, 5) for working in (True, False)]
    assert [(group["weather_code"], group["working_day"]) for group in result["groups"]] == expected_order
    observed, zero, missing = result["groups"][:3]
    assert observed["days"] == 3
    assert observed["total_rentals"] == 4
    assert observed["average_rentals"] == pytest.approx(4 / 3, rel=1e-9, abs=1e-9)
    assert zero["days"] == 1
    assert zero["total_rentals"] == 0
    assert zero["average_rentals"] == pytest.approx(0.0, rel=1e-9, abs=1e-9)
    assert missing["days"] == 0
    assert missing["total_rentals"] is None
    assert missing["average_rentals"] is None


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ("2025-02-30,1,1,10", "dteday must be a date"),
        ("20250401,1,1,10", "dteday must be a date"),
        ("2025-04-01,2,1,10", "workingday must be 0 or 1"),
        ("2025-04-01,1,5,10", "weathersit must be 1, 2, 3, or 4"),
        ("2025-04-01,1,1,-5", "cnt must be a non-negative integer"),
        ("2025-04-01,1,1,3.5", "cnt must be a non-negative integer"),
        ("2025-04-01,1,1,", "cnt must be a non-negative integer"),
        ("2025-04-01,1,1", "expected 4 fields"),
        ("2025-04-01,1,1,10,5", "expected 4 fields"),
        ("2025-04-01,1,1,10\n2025-04-01,1,2,20", "duplicate date 2025-04-01"),
        ('2025-04-01,1,1,"10', "Invalid CSV formatting"),
        ("", "no daily observations"),
    ],
)
def test_rejects_invalid_rows(body, message):
    with pytest.raises(ValueError, match=message):
        analyze_rentals(StringIO(HEADER + body))


def test_requires_columns_and_a_unique_header():
    with pytest.raises(ValueError, match="Missing required columns: cnt"):
        analyze_rentals(StringIO("dteday,workingday,weathersit\n"))
    with pytest.raises(ValueError, match="column names must be unique"):
        analyze_rentals(StringIO("dteday,workingday,weathersit,cnt,cnt\n"))


def test_reads_bom_and_ignores_extra_uci_columns(tmp_path):
    path = tmp_path / "day.csv"
    path.write_text(HEADER.rstrip() + ",instant\n2025-01-01,0,1,100,1\n", encoding="utf-8-sig")
    assert analyze_rentals(path)["records"][0]["rentals"] == 100
    path.write_bytes(b"\xff\xfe\xfd")
    with pytest.raises(ValueError, match="UTF-8"):
        analyze_rentals(path)
