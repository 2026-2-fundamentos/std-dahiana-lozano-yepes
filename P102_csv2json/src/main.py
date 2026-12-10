import csv
import json
from pathlib import Path


def main():
    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "drivers.csv"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "drivers.json"

    fields = ("driverId", "name", "certified", "wage-plan")
    with input_path.open("r", encoding="utf-8", newline="") as file:
        records = [
            {field: row[field] for field in fields}
            for row in csv.DictReader(file)
        ]

    output_path.write_text(
        json.dumps(records, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
