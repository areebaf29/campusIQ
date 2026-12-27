"""Validate the structure of the 25-question benchmark CSV."""
import csv
from pathlib import Path

PATH = Path(__file__).with_name("questions_template.csv")


def main() -> None:
    with PATH.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    ids = [row["question_id"] for row in rows]
    assert len(rows) == 25, f"Expected 25 questions, found {len(rows)}"
    assert len(set(ids)) == 25, "Question IDs must be unique"
    print(f"Benchmark template valid: {len(rows)} rows")


if __name__ == "__main__":
    main()
