from .lectura_datos import leer_tabla


def pregunta_06():
  df = leer_tabla("tbl1.tsv")
  return sorted(df["c4"].str.upper().unique().tolist())