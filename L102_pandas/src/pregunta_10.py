from .lectura_datos import leer_tabla


def pregunta_10():
  df = leer_tabla("tbl0.tsv")
  return (
      df.groupby("c1")["c2"]
      .apply(lambda s: ":".join(str(x) for x in sorted(s)))
      .to_frame()
  )