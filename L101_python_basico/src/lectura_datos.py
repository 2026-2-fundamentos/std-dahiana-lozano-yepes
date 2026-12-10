import csv
import gzip
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"


def leer_datos(ruta=DATA_PATH):
  filas = []
  with gzip.open(ruta, "rt", encoding="utf-8", newline="") as archivo:
    primera_linea = archivo.readline()
    delimitador = "\t" if "\t" in primera_linea else ","
    archivo.seek(0)
    lector = csv.reader(archivo, delimiter=delimitador)
    for columnas in lector:
      if not columnas:
        continue
      if (
          columnas[0] == "letter"
          or not columnas[1].strip().lstrip("-").isdigit()
      ):
        continue
      filas.append(columnas)
  return filas