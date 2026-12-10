from .lectura_datos import leer_datos


def pregunta_12():
  filas = leer_datos()
  sumas = {}
  for fila in filas:
    letra = fila[0]
    suma_fila = sum(int(par.split(":")[1]) for par in fila[4].split(","))
    sumas[letra] = sumas.get(letra, 0) + suma_fila
  return dict(sorted(sumas.items()))