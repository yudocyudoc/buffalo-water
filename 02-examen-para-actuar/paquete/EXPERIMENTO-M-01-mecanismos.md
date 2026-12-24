# M-01 · ¿La pérdida depende del nivel o del tiempo?

Experimento aparte de E1. Estudia cómo **distinguir mecanismos**, no cuándo cerrar.

| | Pérdida por minuto | Primeros 12 minutos | Minuto 24, tras subir la entrada a 4 |
| --- | --- | --- | ---: |
| A | nivel / 40 | Idénticas | 85.4916 |
| B | 2 × (39/40)^t | Idénticas | 91.5713 |

Las dos empiezan en 80. GPT reprodujo el resultado por su cuenta.

**Por qué funciona.** Si la pérdida es a + b × nivel, la razón entre un cambio y el anterior es siempre la misma, también después de mover un flujo. Si depende del tiempo, deja de serlo.

**Qué permite afirmar:** "compatible con una pérdida que depende del nivel en forma lineal". No distingue nivel/40 de nivel/40 + 1/2, y una dependencia no lineal, como la raíz del nivel, no pasa la prueba aunque dependa del nivel. Tampoco detecta un medidor cuyo error dependa del nivel.

**Requisitos:** lecturas exactas e igualmente espaciadas, al menos cuatro antes y cuatro después de mover un flujo, y ningún otro cambio.

**Pregunta para una versión posterior:** ¿puede Buffalo decidir por sí mismo que debe mover el nivel, sin que se lo pidamos? Hoy se detiene en "falta una pieza". Este sería el primer problema real para una biblioteca de mecanismos.

Programa: `mecanismos.py`. Salida: `salidas/mecanismos.txt`.
