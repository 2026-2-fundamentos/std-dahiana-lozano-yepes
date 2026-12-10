from pathlib import Path
import sqlite3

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


def main():
    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "ventas.csv"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(input_path, dtype=str, keep_default_na=False)
    raw_df.columns = [
        col.replace("\ufeff", "").strip().lower().replace(" ", "_")
        for col in raw_df.columns
    ]

    with sqlite3.connect(":memory:") as conn:
        raw_df.to_sql("raw_ventas", conn, index=False, if_exists="replace")
        query = """
        WITH normalized AS (
            SELECT
                ROW_NUMBER() OVER () AS rn,
                TRIM(supplier_id) AS supplier_id,
                TRIM(REPLACE(REPLACE(REPLACE(supplier, '   ', ' '), '  ', ' '), '  ', ' ')) AS supplier,
                'COL' AS country,
                CASE LOWER(REPLACE(REPLACE(REPLACE(TRIM(city), 'Á', 'á'), 'Í', 'í'), 'Ó', 'ó'))
                    WHEN 'bogota' THEN 'Bogotá'
                    WHEN 'bogotá' THEN 'Bogotá'
                    WHEN 'medellin' THEN 'Medellín'
                    WHEN 'medellín' THEN 'Medellín'
                    WHEN 'sopo' THEN 'Sopó'
                    WHEN 'sopó' THEN 'Sopó'
                    WHEN 'tenjo' THEN 'Tenjo'
                    ELSE TRIM(city)
                END AS city,
                CASE
                    WHEN TRIM(purchase_date) LIKE '____-__-__' THEN TRIM(purchase_date)
                    WHEN TRIM(purchase_date) LIKE '____/__/__' THEN REPLACE(TRIM(purchase_date), '/', '-')
                    WHEN TRIM(purchase_date) LIKE '__.__.____' THEN
                        SUBSTR(TRIM(purchase_date), 7, 4) || '-' ||
                        SUBSTR(TRIM(purchase_date), 4, 2) || '-' ||
                        SUBSTR(TRIM(purchase_date), 1, 2)
                    WHEN TRIM(purchase_date) LIKE '__-__-__' THEN
                        '20' || SUBSTR(TRIM(purchase_date), 7, 2) || '-' ||
                        SUBSTR(TRIM(purchase_date), 4, 2) || '-' ||
                        SUBSTR(TRIM(purchase_date), 1, 2)
                    WHEN TRIM(purchase_date) LIKE '__/__/____'
                         AND CAST(SUBSTR(TRIM(purchase_date), 4, 2) AS INT) > 12 THEN
                        SUBSTR(TRIM(purchase_date), 7, 4) || '-' ||
                        SUBSTR(TRIM(purchase_date), 1, 2) || '-' ||
                        SUBSTR(TRIM(purchase_date), 4, 2)
                    WHEN TRIM(purchase_date) LIKE '__/__/____' THEN
                        SUBSTR(TRIM(purchase_date), 7, 4) || '-' ||
                        SUBSTR(TRIM(purchase_date), 4, 2) || '-' ||
                        SUBSTR(TRIM(purchase_date), 1, 2)
                    ELSE TRIM(purchase_date)
                END AS purchase_date,
                CASE
                    WHEN TRIM(amount) IN ('', 'N/A') THEN NULL
                    WHEN UPPER(TRIM(amount)) LIKE '%K' THEN
                        CAST(REPLACE(REPLACE(REPLACE(UPPER(TRIM(amount)), 'K', ''), '$', ''), ',', '') AS REAL) * 1000.0
                    WHEN TRIM(amount) LIKE '%.%.%' THEN
                        CAST(REPLACE(REPLACE(REPLACE(TRIM(amount), 'COP', ''), '$', ''), '.', '') AS REAL)
                    WHEN TRIM(amount) LIKE '%.___' THEN
                        CAST(REPLACE(TRIM(amount), '.', '') AS REAL)
                    ELSE
                        CAST(REPLACE(REPLACE(REPLACE(TRIM(amount), 'COP', ''), '$', ''), ',', '') AS REAL)
                END AS amount,
                CASE
                    WHEN TRIM(discount) IN ('', 'N/A') THEN NULL
                    WHEN TRIM(discount) LIKE '%\%%' ESCAPE '\\' THEN
                        CAST(REPLACE(TRIM(discount), '%', '') AS REAL) / 100.0
                    WHEN CAST(TRIM(discount) AS REAL) > 1.0 THEN
                        CAST(TRIM(discount) AS REAL) / 100.0
                    ELSE
                        CAST(TRIM(discount) AS REAL)
                END AS discount,
                CASE
                    WHEN TRIM(weight) IN ('', 'N/A') THEN NULL
                    WHEN LOWER(TRIM(weight)) LIKE '%ton' THEN
                        CAST(REPLACE(REPLACE(LOWER(TRIM(weight)), 'ton', ''), ',', '.') AS REAL) * 1000.0
                    WHEN LOWER(TRIM(weight)) LIKE '%kg' THEN
                        CAST(REPLACE(REPLACE(LOWER(TRIM(weight)), 'kg', ''), ',', '.') AS REAL)
                    WHEN LOWER(TRIM(weight)) LIKE '%g' THEN
                        CAST(REPLACE(REPLACE(LOWER(TRIM(weight)), 'g', ''), ',', '.') AS REAL) / 1000.0
                    ELSE
                        CAST(REPLACE(TRIM(weight), ',', '.') AS REAL)
                END AS weight,
                CASE
                    WHEN TRIM(units) IN ('', 'N/A') THEN NULL
                    ELSE CAST(TRIM(units) AS INT)
                END AS units,
                CASE
                    WHEN TRIM(unit_price) LIKE '%.%.%.%' THEN
                        ABS(CAST(
                            REPLACE(SUBSTR(TRIM(unit_price), 1, LENGTH(TRIM(unit_price)) - 3), '.', '') ||
                            SUBSTR(TRIM(unit_price), -3)
                        AS REAL))
                    WHEN TRIM(unit_price) LIKE '%.%.%' THEN
                        ABS(CAST(
                            REPLACE(SUBSTR(TRIM(unit_price), 1, LENGTH(TRIM(unit_price)) - 3), '.', '') ||
                            SUBSTR(TRIM(unit_price), -3)
                        AS REAL))
                    ELSE
                        ABS(CAST(REPLACE(REPLACE(TRIM(unit_price), '$', ''), ',', '') AS REAL))
                END AS unit_price,
                CASE
                    WHEN LOWER(TRIM(contact_email)) IN ('', 'sin correo') THEN NULL
                    ELSE TRIM(contact_email)
                END AS contact_email
            FROM raw_ventas
        ),
        deduplicated AS (
            SELECT *,
                   ROW_NUMBER() OVER (PARTITION BY supplier_id ORDER BY rn) AS dup_rn
            FROM normalized
        )
        SELECT
            supplier_id,
            supplier,
            country,
            city,
            purchase_date,
            amount,
            discount,
            weight,
            units,
            unit_price,
            contact_email
        FROM deduplicated
        WHERE dup_rn = 1
        ORDER BY rn
        """
        cleaned = pd.read_sql_query(query, conn)

    cleaned["units"] = cleaned["units"].astype("Int64")
    cleaned[EXPECTED_COLUMNS].to_csv(output_dir / "ventas.csv", index=False)


if __name__ == "__main__":
    main()
