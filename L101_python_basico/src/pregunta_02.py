from .lectura_datos import leer_datos


def pregunta_02():
  filas = leer_datos()
  conteo = {}
  for fila in filas:
    letra = fila[0]
    conteo[letra] = conteo.get(letra, 0) + 1
  return sorted(conteo.items())