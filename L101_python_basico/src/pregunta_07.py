from .lectura_datos import leer_datos


def pregunta_07():
  filas = leer_datos()
  agrupado = {}
  for fila in filas:
    letra = fila[0]
    valor = int(fila[1])
    agrupado.setdefault(valor, []).append(letra)
  return sorted(agrupado.items())