from .lectura_datos import leer_tabla


def pregunta_07():
  df = leer_tabla("tbl0.tsv")
  return df.groupby("c1")["c2"].sum()