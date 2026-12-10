from pathlib import Path
import re
import pandas as pd

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "clusters_report.txt"


def pregunta_01():
  patron_inicio = re.compile(r"^\s*(\d+)\s+(\d+)\s+([\d,]+)\s*%\s+(.*)$")
  registros = []
  actual = None

  with open(DATA_PATH, "r", encoding="utf-8") as archivo:
    for linea in archivo:
      linea_limpia = linea.strip()
      if not linea_limpia or set(linea_limpia) == {"-"}:
        continue

      coincidencia = patron_inicio.match(linea)
      if coincidencia:
        if actual is not None:
          registros.append(actual)
        actual = {
            "cluster": int(coincidencia.group(1)),
            "cantidad_de_palabras_clave": int(coincidencia.group(2)),
            "porcentaje_de_palabras_clave": float(
                coincidencia.group(3).replace(",", ".")
            ),
            "palabras": [coincidencia.group(4).strip()],
        }
      elif actual is not None:
        actual["palabras"].append(linea_limpia)

  if actual is not None:
    registros.append(actual)

  for reg in registros:
    texto = " ".join(reg.pop("palabras"))
    texto = re.sub(r"\s+", " ", texto).strip()
    texto = re.sub(r"\s*,\s*", ", ", texto)
    reg["principales_palabras_clave"] = texto.rstrip(".").strip()

  return pd.DataFrame(registros)