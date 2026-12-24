"""Los cinco ejemplos mínimos que rompían la primera versión. Entrada 5, desagüe 7, horizonte 8; se interviene en el minuto 8.
Cada falla: (qué, minuto en que empieza, cuánto por minuto).      python casos_b.py"""
from fractions import Fraction as F
import evaluar                                                       # pone las rutas
from entorno import Entorno
from explicador import Explicador, redactar as antes
from explicador_b import ExplicadorB, redactar as ahora
from mundos_azar import Azar


class Caso(Azar):
    def __init__(self, fallas, bolsa=60):
        self.plan = fallas; self.u, self.H, self.cap, self.v = F(1), 8, F(4000), F(2000); self.q = {"entrada": F(5), "desagüe": F(7)}
        self.calibra, self.precio, self.minuto, self.bolsa = True, {"agua": 2, "entrada": 2, "desagüe": 3}, 0, bolsa
        self.fallas, self.x, self.y, self.t, self.t1, self.historia, self.efecto, self.ajustado = {}, F(0), F(0), 0, None, [], 2, False
        self.inicio = [(0, self.v)] + self.esperar(8)

    def viva(self, k): return sum((F(x) for que, t, x in self.plan if que == k and self.t >= t), F(0))


CASOS = {"A1 la entrada baja entre dos lecturas": ([("entrada", 15, -2)],), "A2 fuga tapada y luego baja la entrada": ([("otro", 10, -2), ("deriva", 10, 2), ("entrada", 14, -1)],),
         "A3 la entrada baja antes de intervenir": ([("entrada", 4, -1)],), "A4 dos fallas que se tapan dentro del agua": ([("deriva", 8, 1), ("entrada", 12, -1), ("otro", 12, 1)],),
         "A5 fuga tapada y sin dinero para calibrar": ([("deriva", 8, 1), ("otro", 12, -2), ("deriva", 12, 2)], 9)}
if __name__ == "__main__":
    for nombre, c in CASOS.items():
        m = Caso(*c); a = antes(Explicador(Entorno(m, m.bolsa)).investigar()); m = Caso(*c); b = ahora(ExplicadorB(Entorno(m, m.bolsa)).investigar())
        real = [(t, int(h["cambio del agua"]), int(h["deriva del medidor"]), int(h["flujo sin declarar"])) for t, h in enumerate(m.historia)]
        cambios = [x for x, y in zip(real, [None] + real) if y is None or x[1:] != y[1:]]
        print(f"\n######## {nombre}\nREAL (desde el minuto, agua, medidor, sin declarar): {cambios}\n--- primera versión\n{a}\n--- segunda versión\n{b}")
