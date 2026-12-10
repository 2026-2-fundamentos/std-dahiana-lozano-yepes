from .lectura_datos import leer_tabla


def pregunta_13():
  tbl0 = leer_tabla("tbl0.tsv")
  tbl2 = leer_tabla("tbl2.tsv")
  combinada = tbl0.merge(tbl2, on="c0")
  return combinada.groupby("c1")["c5b"].sum()