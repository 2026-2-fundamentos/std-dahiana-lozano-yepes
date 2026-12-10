from .lectura_datos import leer_datos


def pregunta_10():
  filas = leer_datos()
  resultado = []
  for fila in filas:
    letra = fila[0]
    cant_codes = len(fila[3].split(","))
    cant_metrics = len(fila[4].split(","))
    resultado.append((letra, cant_codes, cant_metrics))
  return resultado