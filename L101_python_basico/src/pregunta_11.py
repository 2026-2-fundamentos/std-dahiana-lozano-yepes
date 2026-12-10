from .lectura_datos import leer_datos


def pregunta_11():
  filas = leer_datos()
  sumas = {}
  for fila in filas:
    valor = int(fila[1])
    for codigo in fila[3].split(","):
      sumas[codigo] = sumas.get(codigo, 0) + valor
  return dict(sorted(sumas.items()))