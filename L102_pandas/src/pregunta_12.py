from .lectura_datos import leer_tabla


def pregunta_12():
  df = leer_tabla("tbl2.tsv")
  df["c5"] = df["c5a"] + ":" + df["c5b"].astype(str)
  return (
      df.groupby("c0")["c5"].apply(lambda s: ",".join(sorted(s))).reset_index()
  )