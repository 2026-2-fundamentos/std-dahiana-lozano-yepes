from .lectura_datos import leer_tabla


def pregunta_03():
  df = leer_tabla("tbl0.tsv")
  return df["c1"].value_counts().sort_index()