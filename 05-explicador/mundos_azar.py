"""Recipientes sorteados. Nadie elige los casos: la semilla decide qué falla, cuánto, cuándo, los precios y el presupuesto.
Fallas posibles, sueltas o juntas: pérdida o aporte sin declarar, cambio de la entrada, ajuste que no queda como se pidió, deriva o error fijo del
medidor habitual, deriva o error fijo del otro medidor. Con probabilidad 1/3, una deriva tapa EXACTAMENTE el cambio del agua."""
import random
from fractions import Fraction as F


class Azar:
    def __init__(self, semilla):
        r = random.Random(semilla); self.u = r.choice([F(1), F(3), F(20), F(1, 4), F(1000)]); self.H = r.choice([8, 10, 12, 14, 16]); par = lambda: 2 * r.randint(1, 3)
        a, falta = r.randint(5, 10), r.choice([0, 2, 2, 3, 3, 4]); self.q = {"entrada": F(a), "desagüe": F(a + falta)}; self.cap = F(4000); self.v = F(2000)
        self.calibra = r.random() < .85; self.precio = {"agua": r.randint(1, 4), "entrada": r.randint(2, 5), "desagüe": r.randint(3, 7)}
        self.minuto = r.choice([0, 0, F(1, 5)]); self.bolsa = r.choice([6, 10, 15, 20])
        # qué falla y cuándo (minutos desde la intervención; None = desde el principio)
        cuando = lambda: r.choice([0, 0, 0, r.randint(1, self.H - 2)])
        self.fallas = {}
        if r.random() < .45: self.fallas["otro"] = (cuando(), F(r.choice([-3, -2, -1, 1])))                 # aporte (+) o pérdida (-) por minuto
        if r.random() < .15: self.fallas["entrada"] = (cuando(), F(r.choice([-2, -1, 1])))
        if r.random() < .15: self.fallas["ajuste"] = (0, F(r.choice([-1, 1])))
        if r.random() < .45: self.fallas["deriva"] = (r.choice([None, 0, 0, cuando()]), F(r.choice([-3, -2, -1, 1, 2, 3])))
        if "otro" in self.fallas and r.random() < 1 / 3: t, x = self.fallas["otro"]; self.fallas["deriva"] = (t, -x)
        if r.random() < .15: self.fallas["fijo"] = (None, F(r.choice([-9, -4, 5, 12])))
        if r.random() < .2: self.fallas["deriva otro"] = (r.choice([None, 0]), F(r.choice([-2, -1, 1, 2])))
        if r.random() < .15: self.fallas["fijo otro"] = (None, F(r.choice([-7, 6])))
        self.x, self.y = (self.fallas.get(k, (0, F(0)))[1] for k in ("fijo", "fijo otro")); self.t, self.t1, self.historia = 0, None, []
        self.efecto = max(falta, 2) if falta else 2; self.ajustado = False
        self.inicio = [(0, (self.v + self.x) * self.u)] + self.esperar(self.H)

    def viva(self, k):
        if k not in self.fallas: return F(0)
        cuando, x = self.fallas[k]
        return x if cuando is None or self.t1 is not None and self.t - self.t1 >= cuando else F(0)

    def flujos(self):
        return {"entrada": max(F(0), self.q["entrada"] + self.viva("entrada")), "desagüe": max(F(0), self.q["desagüe"] + (self.viva("ajuste") if self.ajustado else 0)), "otro": self.viva("otro")}

    def esperar(self, minutos):
        out = []
        for _ in range(minutos):
            f = self.flujos(); d = self.viva("deriva"); neto = f["entrada"] - f["desagüe"] + f["otro"]
            self.historia.append({"cambio del agua": neto * self.u, "deriva del medidor": d * self.u, "flujo sin declarar": f["otro"] * self.u, "entrada": f["entrada"] * self.u, "desagüe": f["desagüe"] * self.u})
            self.v += neto; self.x += d; self.y += self.viva("deriva otro"); self.t += 1
            if self.t % 2 == 0: out.append((self.t, (self.v + self.x) * self.u))
        return out

    def presentacion(self):
        u = self.u; ac = lambda c, ca={}, fi={}: {"costo": c, "cambia": {k: v * u for k, v in ca.items()}, "fija": {k: v * u for k, v in fi.items()}}
        return {"acumulacion": "agua", "entradas": ["entrada"], "salidas": ["desagüe"], "capacidad": self.cap * u, "lecturas": self.inicio, "costos": self.precio, "costo_por_minuto": self.minuto,
                "costo_calibrar": 2 if self.calibra else None, "presupuesto": self.bolsa, "objetivo": {"cambio_min": -u / 2, "cambio_max": u / 2, "horizonte": self.H},
                "acciones": {"no hacer nada": ac(0), "A": ac(5, {"entrada": 1}), "B": ac(7, {"desagüe": -self.efecto}), "C": ac(4, {"entrada": -1}), "D": ac(6, {"desagüe": 1})}}

    def medir(self, q): return (self.v + self.y) * self.u if q == "agua" else self.flujos()[q] * self.u
    def calibrar(self): return self.x * self.u if self.calibra else None

    def aplicar(self, a):
        ca = {"A": ("entrada", 1), "B": ("desagüe", -self.efecto), "C": ("entrada", -1), "D": ("desagüe", 1)}.get(a)
        if not ca: return
        self.q[ca[0]] = max(F(0), self.q[ca[0]] + ca[1]); self.ajustado |= ca[0] == "desagüe"
        if self.t1 is None: self.t1 = self.t

    def real(self):
        f = self.flujos(); return {"nivel": self.v * self.u, "balance": (f["entrada"] - f["desagüe"] + f["otro"]) * self.u}
