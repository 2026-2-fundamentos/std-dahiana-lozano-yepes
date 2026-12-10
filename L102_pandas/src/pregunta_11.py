from .lectura_datos import leer_tabla


def pregunta_11():
  df = leer_tabla("tbl1.tsv")
  return (
      df.groupby("c0")["c4"].apply(lambda s: ",".join(sorted(s))).reset_index()
  )