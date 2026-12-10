from .lectura_datos import leer_datos


def pregunta_06():
  filas = leer_datos()
  valores = {}
  for fila in filas:
    for par in fila[4].split(","):
      clave, valor = par.split(":")
      valores.setdefault(clave, []).append(int(valor))
  return [
      (clave, min(vals), max(vals)) for clave, vals in sorted(valores.items())
  ]