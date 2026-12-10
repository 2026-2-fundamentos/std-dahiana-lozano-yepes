from .lectura_datos import leer_tabla


def pregunta_02():
  df = leer_tabla("tbl0.tsv")
  return df.shape[1]