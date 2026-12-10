import hashlib
from pathlib import Path
import sqlite3

import pandas as pd


def _pseudonymize(value: str) -> str:
    digest = hashlib.sha256(str(value).encode("utf-8")).hexdigest()[:12].upper()
    return f"CUST-{digest}"


def main():
    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "raw.csv"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(input_path)

    with sqlite3.connect(":memory:") as conn:
        conn.create_function("pseudonymize", 1, _pseudonymize)
        raw.to_sql("raw_customers", conn, index=False, if_exists="replace")

        query = """
        SELECT
            '********' || SUBSTR(PRINTF('%012d', CAST(loyalty_card_number AS INT)), -4) AS loyalty_card_number,
            annual_spend,
            pseudonymize(CAST(document_id AS TEXT)) AS customer_id,
            CASE
                WHEN age BETWEEN 20 AND 29 THEN '20-29'
                WHEN age BETWEEN 30 AND 39 THEN '30-39'
                WHEN age BETWEEN 40 AND 49 THEN '40-49'
                WHEN age BETWEEN 50 AND 59 THEN '50-59'
                WHEN age BETWEEN 60 AND 69 THEN '60-69'
            END AS age_group,
            CASE city
                WHEN 'Barranquilla' THEN 'Caribe'
                WHEN 'Cartagena' THEN 'Caribe'
                WHEN 'Cali' THEN 'Pacífica'
                ELSE 'Andina'
            END AS region,
            CASE occupation
                WHEN 'Comerciante' THEN 'Comercio y oficios'
                WHEN 'Técnico electricista' THEN 'Comercio y oficios'
                WHEN 'Docente' THEN 'Salud y educación'
                WHEN 'Enfermera' THEN 'Salud y educación'
                WHEN 'Médico' THEN 'Salud y educación'
                WHEN 'Abogada' THEN 'Servicios profesionales'
                WHEN 'Administradora' THEN 'Servicios profesionales'
                WHEN 'Analista financiera' THEN 'Servicios profesionales'
                WHEN 'Contadora' THEN 'Servicios profesionales'
                WHEN 'Arquitecta' THEN 'Tecnología y diseño'
                WHEN 'Diseñadora gráfica' THEN 'Tecnología y diseño'
                WHEN 'Ingeniero de sistemas' THEN 'Tecnología y diseño'
            END AS occupation_group
        FROM raw_customers
        """
        anonymized = pd.read_sql_query(query, conn)

    anonymized.to_csv(output_dir / "anonymized.csv", index=False)


if __name__ == "__main__":
    main()
