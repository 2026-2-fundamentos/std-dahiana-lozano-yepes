from .lectura_datos import leer_datos


def pregunta_03():
  filas = leer_datos()
  sumas = {}
  for fila in filas:
    letra = fila[0]
    sumas[letra] = sumas.get(letra, 0) + int(fila[1])
  return sorted(sumas.items())