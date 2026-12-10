from .lectura_datos import leer_tabla


def pregunta_09():
  df = leer_tabla("tbl0.tsv")
  df["year"] = df["c3"].str.slice(0, 4)
  return df