"""Buffalo separa causas. El que razona es su núcleo (`prototipos.nivel0`), sin cambios. Aquí solo se le agregan piezas:

  - cada causa es un supuesto que se puede retirar («no hay fuga»), igual que en el nivel 0; lo nuevo es que su tamaño depende del nivel o de las llaves;
  - cada lectura trae su margen de error, como una desigualdad más de las que el núcleo ya sabe resolver.

Del núcleo se usan: `cortas` y `_mas_largas` (qué explicaciones cuadran), `_rango` (qué valores caben), `sin_pieza` (nada cuadra).
Elegir el experimento es su `que_probar`: se busca que las explicaciones predigan cosas que no se traslapen; aquí además se mira el precio."""
import os, sys
from fractions import Fraction as F
from itertools import combinations
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
from prototipos.nivel0.algebra import suma
from prototipos.nivel0.nucleo import CONSTANTES, Investigacion, Sistema, _separados

NIVEL, FLUJO, IMPORTA = 2000, 8, F(1, 2)            # IMPORTA: una causa menor que esto por minuto no cambia nada que nos interese
PIERDE = ["fuga", "toma fija", "desagüe", "entrada"]; MEDIDOR = "medidor"
SUPUESTO = {"fuga": "no hay fuga", "toma fija": "no hay una toma fija", "desagüe": "el desagüe da lo que marca", "entrada": "la entrada da lo que marca", MEDIDOR: "el medidor no se desvía"}
CAUSA = {s: c for c, s in SUPUESTO.items()}
num = lambda x: F(round(x * 100), 100)


class Causas(Investigacion):
    def __init__(self):
        self.pruebas = []; super().__init__(Sistema("agua", ["entrada"], ["desagüe"], {}, {}), [(0, NIVEL)])

    def _escribir(self):
        self.ecuaciones, self.libera, self.cero, self.origenes, self._memoria = [], {}, {}, {}, {}
        for c, s in SUPUESTO.items(): self.libera[s] = (c, {c: 1}); self.ecuaciones.append(({c: 1}, frozenset({s})))
        self.no_negativas = [{c: 1} for c in PIERDE]
        for n, (p, agua, marca) in enumerate(self.pruebas):
            e, d, inicio, t = p[:4]; previsto = (e - d) * t
            visto = agua if agua is not None else marca; medio = inicio + visto / 2
            # cuánto puede equivocarse el nivel medio, y con él la fuga: la marca de inicio (15), el error de leer y la curva dentro de la prueba
            margen = 2 + max(0, previsto - visto + 2) * 24 / medio if agua is not None else 2 + (abs(previsto - visto) + 5 * t) * (24 + 2.5 * t) / medio
            for k, y, m in (("agua", agua, False), ("marca", marca, True)):
                if y is None: continue
                r = f"error {k}·{n}"; self.ecuaciones.append((suma((1, {r: 1}), (1, self.espera((e, d, medio, t), m)), (-1, {"": num(y)})), frozenset({CONSTANTES})))
                self.no_negativas += [{r: 1, "": num(margen)}, {r: -1, "": num(margen)}]
        self.supuestos = frozenset({CONSTANTES, *self.libera})

    @staticmethod
    def espera(p, medidor):                         # cuánto cambia el agua (o la marca del medidor) según el tamaño de cada causa
        e, d, n, t = p; e, d, t = F(e), F(d), F(t)
        return suma((-t, {"fuga": F(round(n), NIVEL), "toma fija": F(1), "desagüe": d / FLUJO, "entrada": e / FLUJO}), (t if medidor else 0, {MEDIDOR: 1}), (1, {"": (e - d) * t}))

    def anotar(self, p, obs): self.pruebas.append((p, *obs)); self._escribir()

    def en_pie(self):
        """Las explicaciones con menos fallas y las que cuadran con una más. La segunda lista son hipótesis vivas, no se descartan por gusto."""
        return [frozenset({CONSTANTES})] if self.sin_pieza() else self.cortas() + [e for e in self._mas_largas() if self.importan(e)]

    def tope(self, s, e):
        """Lo más grande que puede ser la causa del supuesto s en la explicación e. None si no tiene tope."""
        r = self._rango(self.libera[s][1], self.supuestos - e); return None if r is None or None in r else max(abs(r[0]), abs(r[1]))

    def importan(self, e): return all((m := self.tope(s, e)) is None or m >= IMPORTA for s in e)

    def tambien(self, e):
        """Causas que podrían estar además de las de e, y hasta de qué tamaño. Solo las que importan."""
        o = {}
        for s in SUPUESTO.values():
            if s in e: continue
            m = self.tope(s, e | {s})
            if m is None or m >= IMPORTA: o[s] = m
        return o

    def nombra(self):
        """La causa, solo si es la única que cuadra y ninguna otra de tamaño que importe cabe junto a ella."""
        v = self.en_pie(); return v[0] if len(v) == 1 and not self.sin_pieza() and not self.tambien(v[0]) else None

    def separa(self, p):
        """(parejas de explicaciones que separa con seguridad, qué tan lejos deja a las demás), según lo que el núcleo predice en cada una."""
        v = self.en_pie(); v = v if len(v) > 1 else v + [v[0] | {s} for s in self.tambien(v[0])]; seguras, cerca = set(), 0
        for m in ([False, True] if p[4] else [True]):
            x = self.espera(p[:4], m); r = [self._rango(x, self.supuestos - e) for e in v]
            for (i, a), (j, b) in combinations(enumerate(r), 2):
                if _separados(a, b) and max(a[0] - b[1], b[0] - a[1]) > 2 * 2: seguras.add((i, j))
                elif None not in a + b: cerca += float(min(1, abs(sum(a) - sum(b)) / 2 / (6 + (a[1] - a[0] + b[1] - b[0]) / 2)))
        return len(seguras), cerca / len(v) ** 2

    def predecir(self, e, d, n, t):
        if self.sin_pieza(): return None
        r = [self._rango(self.espera((e, d, n + (e - d) * t / 2, t), False), self.supuestos - x) for x in self.en_pie()]
        return None if any(None in x for x in r) else (float(min(a for a, _ in r)), float(max(b for _, b in r)))


def investigar(mundo, comprobar=1):
    """Devuelve la investigación y la causa que nombra, o None. Nunca nombra sin haberla comprobado con una prueba lejana después de tener candidata."""
    i, k, sabidas = Causas(), "calibrar" not in mundo.bloqueado, 0
    todas = [(e, d, n, 20, k) for e in (4, 8, 12) for d in (4, 8, 12) for n in (1000, 2000, 3000)]; hechas = []
    def probar(p): hechas.append(p); i.anotar(p, mundo.probar(p))
    probar((8, 8, 2000, 20, k)); nombrada = None
    lejos = lambda p: min(abs(p[0] - q[0]) / 4 + abs(p[1] - q[1]) / 4 + abs(p[2] - q[2]) / 1000 for q in hechas)
    while not i.sin_pieza():
        op = [p for p in todas if p not in hechas and mundo.se_puede(p)]
        if not op: break
        if i.nombra() is not None:
            if sabidas >= comprobar: nombrada = i.nombra(); break
            p = max(op, key=lambda p: (lejos(p), -mundo.costo(p)))
            if not lejos(p): break
            sabidas += 1; probar(p); continue
        v = {p: i.separa(p) for p in op}; seguras = [p for p in op if v[p][0]]
        probar(max(seguras, key=lambda p: v[p][0] / mundo.costo(p)) if seguras else max(op, key=lambda p: (v[p][1] ** 2 / mundo.costo(p), lejos(p))))
    if nombrada is None and i.nombra() is not None and sabidas >= comprobar: nombrada = i.nombra()
    return i, nombrada


def redactar(i, nombrada):
    if i.sin_pieza(): return "NINGUNA de las causas que conozco cuadra con lo observado."
    f = lambda e: " y ".join(CAUSA[s] for s in sorted(e)) or "nada"; r = lambda e: ", ".join(f"{CAUSA[s]} entre {float(a):.2g} y {float(b):.2g}" for s in sorted(e) for a, b in [i._rango(i.libera[s][1], i.supuestos - e)] if None not in (a, b))
    if nombrada is not None: return f"CAUSA: {f(nombrada)}" + (f" ({r(nombrada)})" if nombrada else "") + f". Comprobada con una prueba que no se usó para encontrarla. Otra causa, si la hay, es menor de {float(IMPORTA)} por minuto."
    v = i.en_pie(); return "NO SÉ cuál: " + " | ".join(f(e) for e in v) + ("" if len(v) > 1 else ". Podría haber además: " + ", ".join(CAUSA[s] for s in i.tambien(v[0]) ) if i.tambien(v[0]) else ". Me falta comprobarla") + "."
