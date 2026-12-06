"""Compare captured CLI, Docker, or API outputs under the documented agreement rules."""

import argparse
import json
from pathlib import Path

TOLERANCE = 1e-9


def compare(expected, actual, path=()):
    if type(expected) is not type(actual):
        raise ValueError(f"{path}: expected {type(expected).__name__}, got {type(actual).__name__}")
    if isinstance(expected, dict):
        if expected.keys() != actual.keys():
            raise ValueError(f"{path}: expected keys {list(expected)}, got {list(actual)}")
        for key, value in expected.items():
            compare(value, actual[key], (*path, key))
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            raise ValueError(f"{path}: expected {len(expected)} entries, got {len(actual)}")
        for index, (first, second) in enumerate(zip(expected, actual, strict=True)):
            compare(first, second, (*path, index))
    elif isinstance(expected, float) and (
        path == ("average_rentals",)
        or (len(path) == 3 and path[0] == "groups" and path[-1] == "average_rentals")
    ):
        if not abs(actual - expected) <= max(TOLERANCE, TOLERANCE * abs(expected)):
            raise ValueError(f"{path}: expected {expected!r}, got {actual!r}")
    elif expected != actual:
        raise ValueError(f"{path}: expected {expected!r}, got {actual!r}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    try:
        reference = json.loads(args.reference.read_text(encoding="utf-8"))
        candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
        compare(reference, candidate)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Comparison failed: {error}\n")
    print(f"Match: {args.reference} and {args.candidate}")


if __name__ == "__main__":
    main()
