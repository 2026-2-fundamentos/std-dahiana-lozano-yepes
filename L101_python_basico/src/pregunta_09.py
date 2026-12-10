from .lectura_datos import leer_datos


def pregunta_09():
  filas = leer_datos()
  conteo = {}
  for fila in filas:
    for par in fila[4].split(","):
      clave = par.split(":")[0]
      conteo[clave] = conteo.get(clave, 0) + 1
  return dict(sorted(conteo.items()))