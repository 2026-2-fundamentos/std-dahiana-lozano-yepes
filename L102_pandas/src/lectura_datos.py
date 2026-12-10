from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def leer_tabla(nombre_archivo):
  return pd.read_csv(DATA_DIR / nombre_archivo, sep="\t")