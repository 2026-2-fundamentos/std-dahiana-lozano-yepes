from pathlib import Path
import re

import pandas as pd

EXPECTED_COLUMNS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]

CITY_MAP = {
    "bogota": "Bogotá",
    "bogotá": "Bogotá",
    "medellin": "Medellín",
    "medellín": "Medellín",
    "sopo": "Sopó",
    "sopó": "Sopó",
    "tenjo": "Tenjo",
}

DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%d.%m.%Y", "%d-%m-%y", "%d/%m/%Y", "%m/%d/%Y")


def _clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip())


def _parse_date(value: str) -> str:
    text = value.strip()
    for fmt in DATE_FORMATS:
        parsed = pd.to_datetime(text, format=fmt, errors="coerce")
        if pd.notna(parsed):
            return parsed.strftime("%Y-%m-%d")
    raise ValueError(f"Unrecognized date format: {value}")


def _parse_currency(value: str) -> float | None:
    text = value.strip()
    if text in {"", "N/A"}:
        return None
    text = text.replace("COP", "").replace("$", "").replace(" ", "")
    multiplier = 1.0
    if text.upper().endswith("K"):
        multiplier = 1000.0
        text = text[:-1]
    if "," in text and "." in text:
        text = text.replace(",", "")
    elif "," in text:
        text = text.replace(",", "")
    elif text.count(".") > 1:
        parts = text.split(".")
        if len(parts[-1]) == 2:
            text = "".join(parts[:-1]) + "." + parts[-1]
        else:
            text = "".join(parts)
    elif "." in text:
        left, right = text.split(".", 1)
        if len(right) == 3 and len(left) >= 1:
            text = left + right
    return abs(float(text) * multiplier)


def _parse_discount(value: str) -> float | None:
    text = value.strip()
    if text in {"", "N/A"}:
        return None
    if text.endswith("%"):
        return float(text[:-1].strip()) / 100.0
    num = float(text)
    return num / 100.0 if num > 1.0 else num


def _parse_weight(value: str) -> float | None:
    text = value.strip().lower()
    if text in {"", "n/a"}:
        return None
    if text.endswith("ton"):
        num = float(text[:-3].strip().replace(",", "."))
        return num * 1000.0
    if text.endswith("kg"):
        return float(text[:-2].strip().replace(",", "."))
    if text.endswith("g"):
        num = float(text[:-1].strip().replace(",", "."))
        return num / 1000.0
    return float(text.replace(",", "."))


def main():
    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "ventas.csv"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_path, dtype=str, keep_default_na=False)
    df.columns = [
        col.replace("\ufeff", "").strip().lower().replace(" ", "_")
        for col in df.columns
    ]

    df["supplier_id"] = df["supplier_id"].str.strip()
    df["supplier"] = df["supplier"].map(_clean_text).str.title()
    df["country"] = "COL"
    df["city"] = df["city"].str.strip().str.lower().map(CITY_MAP)
    df["purchase_date"] = df["purchase_date"].map(_parse_date)
    df["amount"] = df["amount"].map(_parse_currency)
    df["discount"] = df["discount"].map(_parse_discount)
    df["weight"] = df["weight"].map(_parse_weight)
    df["units"] = pd.to_numeric(df["units"].replace({"": pd.NA, "N/A": pd.NA}), errors="coerce").astype("Int64")
    df["unit_price"] = df["unit_price"].map(_parse_currency)
    df["contact_email"] = df["contact_email"].str.strip().replace({"sin correo": pd.NA, "": pd.NA})

    df = df.drop_duplicates(subset=["supplier_id"]).reset_index(drop=True)
    df = df[EXPECTED_COLUMNS]
    df.to_csv(output_dir / "ventas.csv", index=False)


if __name__ == "__main__":
    main()
