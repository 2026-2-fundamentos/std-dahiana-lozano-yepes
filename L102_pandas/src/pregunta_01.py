from .lectura_datos import leer_tabla


def pregunta_01():
  df = leer_tabla("tbl0.tsv")
  return len(df)