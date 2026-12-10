from .lectura_datos import leer_datos


def pregunta_08():
  filas = leer_datos()
  agrupado = {}
  for fila in filas:
    letra = fila[0]
    valor = int(fila[1])
    agrupado.setdefault(valor, set()).add(letra)
  return [(valor, sorted(letras)) for valor, letras in sorted(agrupado.items())]