import json
import math
from pathlib import Path
import re

import pandas as pd


REQUIRED_COLUMNS = [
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
MISSING_TOKENS = {"", "N/A"}
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _is_invalid_numeric_unit(value):
    if value in MISSING_TOKENS:
        return False
    try:
        numeric = float(value)
    except ValueError:
        return False
    return not math.isfinite(numeric) or numeric <= 0 or not numeric.is_integer()


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "ventas.csv.gz"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "data_quality_report.json"

    df = pd.read_csv(input_path, dtype=str, keep_default_na=False)
    df.columns = [
        col.replace("\ufeff", "").strip().lower().replace(" ", "_")
        for col in df.columns
    ]

    required_set = set(REQUIRED_COLUMNS)
    actual_set = set(df.columns)

    missing_required_columns = sorted(required_set - actual_set)
    unexpected_columns = sorted(actual_set - required_set)

    duplicate_supplier_id_row_count = (
        int(df["supplier_id"].duplicated(keep=False).sum())
        if "supplier_id" in df.columns
        else 0
    )

    missing_value_count_by_column = {
        col: int(df[col].isin(MISSING_TOKENS).sum()) for col in df.columns
    }

    invalid_email_count = (
        int(
            sum(
                not EMAIL_PATTERN.match(value)
                for value in df["contact_email"]
            )
        )
        if "contact_email" in df.columns
        else 0
    )

    invalid_unit_count = (
        int(sum(_is_invalid_numeric_unit(value) for value in df["units"]))
        if "units" in df.columns
        else 0
    )

    country_values = (
        sorted(df["country"].unique().tolist())
        if "country" in df.columns
        else []
    )

    report = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_required_columns": missing_required_columns,
        "unexpected_columns": unexpected_columns,
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_supplier_id_row_count": duplicate_supplier_id_row_count,
        "missing_value_count_by_column": missing_value_count_by_column,
        "invalid_email_count": invalid_email_count,
        "invalid_unit_count": invalid_unit_count,
        "country_values": country_values,
    }

    output_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return report
