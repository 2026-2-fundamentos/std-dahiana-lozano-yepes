from .lectura_datos import leer_datos


def pregunta_05():
  filas = leer_datos()
  valores = {}
  for fila in filas:
    letra = fila[0]
    valor = int(fila[1])
    valores.setdefault(letra, []).append(valor)
  return [
      (letra, max(vals), min(vals)) for letra, vals in sorted(valores.items())
  ]
