"""Experimento M-01, aparte de E1: ¿la pérdida depende del nivel o del tiempo?   python mecanismos.py
Ley exacta: si la pérdida es a + b·nivel, la razón entre un cambio y el anterior es la misma siempre, también tras cambiar un flujo."""
from fractions import Fraction as F

LEYES = {"nivel/40": lambda n, t: n / 40, "2·(39/40)^t": lambda n, t: F(2) * F(39, 40) ** t, "constante 1": lambda n, t: F(1),
         "empieza en el minuto 5": lambda n, t: F(t >= 5), "nivel/40 + 1/2": lambda n, t: n / 40 + F(1, 2),
         "raíz del nivel": lambda n, t: F(round(1000 * float(n) ** .5 / 4.5), 1000)}


def lecturas(ley, entra):
    n, out = F(80), [F(80)]
    for t in range(24):
        n += (entra if t >= 12 else 0) - ley(n, t)
        if t % 2: out.append(n)
    return out


def razones(l):
    d = [b - a for a, b in zip(l, l[1:])]
    return {None if x == 0 else y / x for x, y in zip(d, d[1:])}


if __name__ == "__main__":
    base = lecturas(LEYES["nivel/40"], F(4))
    for k, ley in LEYES.items():
        l = lecturas(ley, F(4)); a, b = razones(l[:7]), razones(l[6:])
        fijo = lambda r: len(r) == 1 and None not in r
        ve = "compatible con el nivel" if fijo(a) and a == b and a != {F(1)} else "no la explica solo el nivel, en forma lineal"
        print(f"{k:24} primeros 12 min iguales a nivel/40: {str(l[:7] == base[:7]):5}  minuto 24: {float(l[-1]):.4f}  razón antes: {float(next(iter(a))) if fijo(a) else 'varía'}  después: {float(next(iter(b))) if fijo(b) else 'varía'}  -> {ve}")
