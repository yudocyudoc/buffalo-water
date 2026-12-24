"""Pruebas de cientifico.py. Un programa sencillo que cumple las once reglas, y once versiones estropeadas: cada una debe señalarla su regla.
    python reproducir.py usar probar_cientifico.py"""
import unittest
from fractions import Fraction as F
import cientifico as C
from adaptador import AGUA, MEDIDOR, OTRO, Azar
from entorno import SinFondos

SEMILLAS = range(9200100, 9200124)


class Restador:
    """Actúa, calibra, mide los flujos al empezar el lapso y vuelve a calibrar dos veces. `mal` dice qué error se le mete."""
    def __init__(self, env, mal=""): self.env, self.mal, self.compras, self.cortes, self.i = env, mal, [], [], None
    def rehacer(self): pass

    def comprar(self, q): self.compras.append((self.env.ahora, 3, "patrón" if q == "calibrar" else q, self.env.calibrar() if q == "calibrar" else self.env.medir(q)))

    def investigar(self):
        e = self.env; b = next((a for a, d in e.acciones.items() if any(v < 0 for v in d["cambia"].values()) and d["costo"] == 7), None); flujos = [*e.entradas, *e.salidas]
        if e.costo_calibrar is None: return
        if b: e.aplicar(b); self.cortes.append((e.ahora, b))
        try:
            self.comprar("calibrar"); caben = e.gasto_info + sum(e.costos[q] for q in flujos) + e.costo_calibrar + 4 * e.costo_minuto <= e.presupuesto
            for q in flujos[:1] if self.mal == "ID-01" else flujos if caben and self.mal != "caudal al final" else []: self.comprar(q)
            e.esperar(4); self.comprar("calibrar")
            if self.mal == "caudal al final" and caben: [self.comprar(q) for q in flujos]
            e.esperar(2); self.comprar("calibrar")
        except SinFondos: pass

    def informe(self):
        e, h, mal = self.env, dict(self.env.lecturas), self.mal; P = sorted((t, v) for t, _, q, v in self.compras if q == "patrón"); lapsos, texto = [], []
        flujos = {t: {q: v for s, _, q, v in self.compras if s == t and q != "patrón"} for t, *_ in self.compras}; roto = not C.recta([p for p in e.lecturas if P and P[0][0] <= p[0]])
        for (a, x), (b, y) in zip(P, P[1:]):
            if a == b: continue
            agua = (y - x) / (b - a)
            if mal == "OBS-01": agua = (y - x) / (2 * sum(a < t <= b for t in h))                          # cuenta lecturas, no minutos
            if mal == "EVI-01": agua = (y - x) / (b - a) * len(P) / len({t for t, _ in P})        # cuenta calibraciones, no minutos
            if mal == "ALC-01": agua = (P[-1][1] - P[0][1]) / (P[-1][0] - P[0][0])
            if mal == "DIM-01" and abs(agua) < 2: agua = F(0)
            l = {"desde": a, "hasta": b, "mide": {AGUA: agua, MEDIDOR: (h[b] - h[a]) / (b - a) - agua}, "si": {}}; m = flujos.get(b if mal == "caudal al final" else a, {})
            if all(q in m for q in [*e.entradas, *e.salidas]) and (mal == "REF-01" or C.recta([p for p in e.lecturas if a <= p[0] <= b])):
                l["si"][OTRO] = agua - sum(m[q] for q in e.entradas) + sum(m[q] for q in e.salidas); texto.append("no hay nada sin declarar" if mal == "CUA-01" else f"SI nada cambió, lo no declarado suma {l['si'][OTRO]}")
            lapsos.append(l)
        if not any(l["si"] for l in lapsos): texto.append("NO SÉ si hay flujo sin declarar" + ("" if mal == "LIM-01" else ": sin un patrón no se puede saber" if e.costo_calibrar is None else ": no me alcanzó el dinero, o algo cambió y ni con más se sabría"))
        return {"lapsos": [] if mal == "VIA-01" and roto else lapsos, "ocultos": [], "hipotesis": [], "en palabras": [], "cambio oculto": roto, "texto": "\n".join(texto)}


def frases(mal):
    def f(r):
        out = C.frases_08(r)
        for x in out:
            if mal == "PRE-01": x["supone"] = set()
            if mal == "JUS-01" and x["clase"] == "MEDIDO": x["forma"] = "cada minuto"
        return out
    return f


def señala(mal, reglas=tuple(C.REGLAS), semillas=SEMILLAS):
    P = C.Programa(lambda env: Restador(env, mal), lambda r: r["texto"], frases(mal)); return {r: [x for s in semillas for x in f(P, s) if x[1]] for r in reglas for f in [C.FUNCIONES[r]]}


class Cientifico(unittest.TestCase):
    def test_el_programa_correcto_pasa_las_once(self):
        for r, malos in señala("").items():
            with self.subTest(r): self.assertEqual(malos, [])

    def test_cada_error_lo_señala_su_regla(self):
        for mal, regla in [(r, r) for r in C.REGLAS] + [("caudal al final", "PRE-01"), ("caudal al final", "ALC-01")]:
            with self.subTest(mal): self.assertTrue(señala(mal, [regla], range(9200100, 9201100) if regla == "REF-01" else SEMILLAS)[regla])      # un cambio visible a mitad de lapso es raro

    # ---------- intentos de refutar las reglas: cambios que SÍ deben poder cambiar la conclusión
    def setUp(self): self.P = C.Programa(Restador, lambda r: r["texto"], C.frases_08); self.x = next(x for s in SEMILLAS if Azar(s).calibra and len((x := self.P.correr(Azar(s))).compras) >= 5)

    def test_quitar_el_propio_operando_si_cambia(self):
        a = self.P.leer(self.x); b = C.con(self.P, self.x, compras=self.x.compras[1:]); self.assertNotEqual(C.firma(a["frases"]), C.firma(b["frases"]))

    def test_dos_mediciones_iguales_en_minutos_distintos_no_son_una_copia(self):
        t, o, q, v = self.x.compras[0]; b = C.con(self.P, self.x, compras=[*self.x.compras, (t + 2, o, q, v)]); self.assertNotEqual(C.firma(self.P.leer(self.x)["frases"]), C.firma(b["frases"]))

    def test_cambiar_solo_la_etiqueta_de_la_unidad_se_nota(self):
        y = self.P.correr(C.Visto(self.x.env._mundo.__class__(next(s for s in SEMILLAS if Azar(s).calibra)), k=1000)); l = self.P.leer(y); self.assertNotEqual(C.firma(C.deshacer(l, k=1000)["frases"]), C.firma(l["frases"]))

    def test_quitar_el_contraejemplo_puede_levantar_la_refutacion(self):
        self.assertFalse(C.recta([(0, 0), (2, 5), (4, 0)])); self.assertTrue(C.recta([(0, 0), (4, 0)]))


if __name__ == "__main__": unittest.main(argv=["probar_cientifico"])
