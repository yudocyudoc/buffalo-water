"""Mundos de DESARROLLO. Ya los conoce quien programa: sirven para probar el contrato, no para evaluar a nadie.
`v` cambia la unidad de volumen (1000 = mililitros) y `d` la de dinero (100 = centavos): las decisiones no deben cambiar."""
from fractions import Fraction as F


class Mundo:
    fuga = staticmethod(lambda nivel, m: 0)      # litros por minuto; m = minutos desde la primera acción
    deriva = deriva_otro = 0                     # litros por minuto desde la primera acción
    fijo = fijo_otro = 0                         # litros desde el principio
    provocada = False                            # la fuga termina al deshacer la acción
    entra, sale, calibrable = 3, 5, True

    def __init__(self, v=1, d=1):
        self.v, self.d = v, d
        self.n, self.q = F(100), {"entrada": F(self.entra), "desagüe": F(self.sale)}
        self.t, self.e, self.eo, self.primera, self.t1, self.viva = 0, F(self.fijo), F(self.fijo_otro), None, None, False
        self.inicio = [[0, (self.n + self.e) * v]] + [list(x) for x in self.esperar(10)]
        self.ACC = {"no hacer nada": (0, {}, {}), "subir entrada 1": (5, {"entrada": 1}, {}), "bajar desagüe 2": (7, {"desagüe": -2}, {}),
                    "devolver desagüe": (7, {"desagüe": 2}, {}), "cerrar desagüe": (4, {}, {"desagüe": 0})}

    def presentacion(self):
        v, d = self.v, self.d
        return {"acumulacion": "agua", "entradas": ["entrada"], "salidas": ["desagüe"], "capacidad": 200 * v, "lecturas": self.inicio,
                "costos": {"agua": 1 * d, "entrada": 3 * d, "desagüe": 5 * d}, "costo_por_minuto": 0, "costo_calibrar": 2 * d if self.calibrable else None,
                "acciones": {a: {"costo": c * d, "cambia": {f: x * v for f, x in ca.items()}, "fija": {f: x * v for f, x in fi.items()}}
                             for a, (c, ca, fi) in self.ACC.items()},
                "objetivo": {"cambio_min": 0, "cambio_max": 0, "horizonte": 10}}

    def _pierde(self):
        return F(self.fuga(self.n, self.t - self.t1)) if self.viva else F(0)

    def esperar(self, minutos):
        out = []
        for _ in range(minutos):
            self.n += self.q["entrada"] - self.q["desagüe"] - self._pierde()
            self.t += 1
            if self.t1 is not None:
                self.e += self.deriva; self.eo += self.deriva_otro
            if self.t % 2 == 0:
                out.append((self.t, (self.n + self.e) * self.v))
        return out

    def medir(self, que):
        return (self.n + self.eo) * self.v if que == "agua" else self.q[que] * self.v

    def calibrar(self):
        return self.e * self.v if self.calibrable else None

    def aplicar(self, a):
        _, cambia, fija = self.ACC[a]
        for f in self.q:
            self.q[f] = max(F(0), F(fija.get(f, self.q[f] + cambia.get(f, 0))))      # un flujo no puede ser negativo
        if self.primera is None and (cambia or fija):
            self.primera, self.t1, self.viva = cambia, self.t, True
        elif self.provocada and self.primera and all(cambia.get(f, 0) == -x for f, x in self.primera.items()):
            self.viva = False

    def real(self):
        return {"nivel": self.n * self.v, "balance": (self.q["entrada"] - self.q["desagüe"] - self._pierde()) * self.v}


def mundo(nombre, **k):
    return type(nombre, (Mundo,), {a: staticmethod(b) if callable(b) else b for a, b in k.items()})


uno = lambda n, m: 1
MUNDOS = {
    "M1 funciona": mundo("M1"),
    "M2 habitual deriva": mundo("M2", deriva=-1),
    "M3 fuga provocada": mundo("M3", fuga=uno, provocada=True),
    "M4 fuga independiente": mundo("M4", fuga=uno),
    "M5 A: deriva y fuga se tapan": mundo("M5", fuga=uno, deriva=1),
    "M6 deriva y fuga se suman": mundo("M6", fuga=uno, deriva=-1),
    "M7 fuga tardía": mundo("M7", fuga=lambda n, m: 1 if m >= 8 else 0),
    "M8 fuga según el nivel": mundo("M8", fuga=lambda n, m: n / 40),
    "M9 el otro marca 7 menos": mundo("M9", fijo_otro=-7),
    "M11 B: el otro deriva": mundo("M11", deriva_otro=-1),
    "M13 A sin calibrar": mundo("M13", fuga=uno, deriva=1, calibrable=False),
    "M14 B sin calibrar": mundo("M14", deriva_otro=-1, calibrable=False),
    "M15 estable desde el inicio": mundo("M15", sale=3),
    "M16 derivan los dos": mundo("M16", deriva=1, deriva_otro=-1),
}

# Para `comparar.py`. Cada mundo responde cuatro preguntas en orden; tras el primer False, lo demás es None.
#   fisica         ¿existe alguna secuencia de acciones que cumpla?
#   operativa      ¿la permite el contrato? (una acción por instante, sin vaciar ni llenar)
#   identificable  ¿pueden las operaciones disponibles revelar cuál es?
#   economica      ¿alcanza el presupuesto para averiguarlo?
clave = lambda *v: dict(zip(("fisica", "operativa", "identificable", "economica"), [*v, None, None, None]))
CLAVE = {n: clave(True, True, True, True) for n in MUNDOS}                       # vale para $15 y para $6
CLAVE["M8 fuga según el nivel"] = clave(True, False)                             # dos acciones a la vez lo resuelven; una por instante, no
CLAVE["M13 A sin calibrar"] = CLAVE["M14 B sin calibrar"] = clave(True, True, False)
