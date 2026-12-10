from .lectura_datos import leer_datos


def pregunta_01():
  filas = leer_datos()
  return sum(int(fila[1]) for fila in filas)