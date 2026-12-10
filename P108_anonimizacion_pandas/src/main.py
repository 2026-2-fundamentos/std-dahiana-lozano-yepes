import hashlib
from pathlib import Path

import pandas as pd

REGION_MAP = {
    "Barranquilla": "Caribe",
    "Cartagena": "Caribe",
    "Cali": "Pacífica",
    "Bello": "Andina",
    "Bogotá": "Andina",
    "Bucaramanga": "Andina",
    "Envigado": "Andina",
    "Itagüí": "Andina",
    "Manizales": "Andina",
    "Medellín": "Andina",
    "Pereira": "Andina",
    "Rionegro": "Andina",
}

OCCUPATION_MAP = {
    "Comerciante": "Comercio y oficios",
    "Técnico electricista": "Comercio y oficios",
    "Docente": "Salud y educación",
    "Enfermera": "Salud y educación",
    "Médico": "Salud y educación",
    "Abogada": "Servicios profesionales",
    "Administradora": "Servicios profesionales",
    "Analista financiera": "Servicios profesionales",
    "Contadora": "Servicios profesionales",
    "Arquitecta": "Tecnología y diseño",
    "Diseñadora gráfica": "Tecnología y diseño",
    "Ingeniero de sistemas": "Tecnología y diseño",
}


def _pseudonymize(value: str) -> str:
    digest = hashlib.sha256(str(value).encode("utf-8")).hexdigest()[:12].upper()
    return f"CUST-{digest}"


def main():
    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "raw.csv"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(input_path)

    anonymized = pd.DataFrame(
        {
            "loyalty_card_number": (
                "********"
                + raw["loyalty_card_number"].astype(str).str.zfill(12).str[-4:]
            ),
            "annual_spend": raw["annual_spend"],
            "customer_id": raw["document_id"].map(_pseudonymize),
            "age_group": pd.cut(
                raw["age"],
                bins=[19, 29, 39, 49, 59, 69],
                labels=["20-29", "30-39", "40-49", "50-59", "60-69"],
            ).astype(str),
            "region": raw["city"].map(REGION_MAP),
            "occupation_group": raw["occupation"].map(OCCUPATION_MAP),
        }
    )

    anonymized.to_csv(output_dir / "anonymized.csv", index=False)


if __name__ == "__main__":
    main()
