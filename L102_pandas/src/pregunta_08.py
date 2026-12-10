from .lectura_datos import leer_tabla


def pregunta_08():
  df = leer_tabla("tbl0.tsv")
  df["suma"] = df["c0"] + df["c2"]
  return df