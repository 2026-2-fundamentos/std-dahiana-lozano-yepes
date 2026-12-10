from .lectura_datos import leer_datos


def pregunta_04():
  filas = leer_datos()
  conteo = {}
  for fila in filas:
    mes = fila[2].split("-")[1]
    conteo[mes] = conteo.get(mes, 0) + 1
  return sorted(conteo.items())