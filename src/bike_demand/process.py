"""Read one observation per day and summarize demand by weather and day type."""

import csv
from datetime import date
from pathlib import Path
from typing import TextIO, TypedDict

REQUIRED_COLUMNS = ("dteday", "workingday", "weathersit", "cnt")
WEATHER_CODES = (1, 2, 3, 4)


class DailyRental(TypedDict):
    date: str
    working_day: bool
    weather_code: int
    rentals: int


class GroupSummary(TypedDict):
    weather_code: int
    working_day: bool
    days: int
    total_rentals: int | None
    average_rentals: float | None


class Analysis(TypedDict):
    start_date: str
    end_date: str
    days: int
    total_rentals: int
    average_rentals: float
    groups: list[GroupSummary]
    records: list[DailyRental]


def analyze_rentals(source: str | Path | TextIO) -> Analysis:
    """Analyze a UTF-8 daily CSV path or an open text stream."""
    try:
        if isinstance(source, (str, Path)):
            with Path(source).open(encoding="utf-8-sig", newline="") as stream:
                records = _read_records(stream)
        else:
            records = _read_records(source)
    except UnicodeDecodeError as error:
        raise ValueError("Save the CSV with UTF-8 encoding.") from error
    except csv.Error as error:
        raise ValueError(f"Invalid CSV formatting: {error}") from error

    counts: dict[tuple[int, bool], list[int]] = {
        (weather, working_day): []
        for weather in WEATHER_CODES
        for working_day in (True, False)
    }
    for record in records:
        group_key = (record["weather_code"], record["working_day"])
        counts[group_key].append(record["rentals"])

    groups: list[GroupSummary] = []
    for (weather, working_day), rentals in counts.items():
        group_total = sum(rentals)
        groups.append(
            {
                "weather_code": weather,
                "working_day": working_day,
                "days": len(rentals),
                "total_rentals": group_total if rentals else None,
                "average_rentals": group_total / len(rentals) if rentals else None,
            }
        )

    total = sum(record["rentals"] for record in records)
    return {
        "start_date": records[0]["date"],
        "end_date": records[-1]["date"],
        "days": len(records),
        "total_rentals": total,
        "average_rentals": total / len(records),
        "groups": groups,
        "records": records,
    }


def _read_records(stream: TextIO) -> list[DailyRental]:
    reader = csv.DictReader(stream, strict=True)
    columns = reader.fieldnames or []
    missing = [column for column in REQUIRED_COLUMNS if column not in columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}.")
    if len(columns) != len(set(columns)):
        raise ValueError("CSV column names must be unique.")

    records: list[DailyRental] = []
    seen: set[str] = set()
    for row in reader:
        line = reader.line_num
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"Line {line}: expected {len(columns)} fields.")
        record = _parse_row(row, line)
        day = record["date"]
        if day in seen:
            raise ValueError(f"Line {line}: duplicate date {day}. Use one row per day.")
        seen.add(day)
        records.append(record)

    if not records:
        raise ValueError("The CSV has a header but no daily observations.")
    return sorted(records, key=lambda record: record["date"])


def _parse_row(row: dict[str, str], line: int) -> DailyRental:
    day = row["dteday"].strip()
    try:
        parsed = date.fromisoformat(day)
        if parsed.isoformat() != day:
            raise ValueError
    except ValueError as error:
        raise ValueError(f"Line {line}: dteday must be a date in YYYY-MM-DD format.") from error

    working_day = row["workingday"].strip()
    if working_day not in {"0", "1"}:
        raise ValueError(f"Line {line}: workingday must be 0 or 1.")

    weather = row["weathersit"].strip()
    if weather not in {"1", "2", "3", "4"}:
        raise ValueError(f"Line {line}: weathersit must be 1, 2, 3, or 4.")

    rentals = row["cnt"].strip()
    if not (rentals.isascii() and rentals.isdigit() and len(rentals) <= 9):
        raise ValueError(f"Line {line}: cnt must be a non-negative integer of at most 9 digits.")
    return {
        "date": day,
        "working_day": working_day == "1",
        "weather_code": int(weather),
        "rentals": int(rentals),
    }
