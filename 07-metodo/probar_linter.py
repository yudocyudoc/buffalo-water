"""Pruebas del linter: qué debe señalar, qué debe dejar pasar y si el buscador de mundos compatibles dice la verdad.
    python reproducir.py usar probar_linter.py"""
import sys, unittest
from fractions import Fraction as F
import adaptador as A, linter as L
from adaptador import AGUA, MEDIDOR, OTRO, Azar
from compatibles import compatibles, observado
from entorno import Entorno

SEMILLAS = range(3000, 3024)                                       # no se usaron para escribir las reglas


def repetir(m, registro):
    env = Entorno(m, 999)
    for x in registro:
        op, _, que = x["operacion"].partition(" ")
        env.esperar(int(que)) if op == "esperar" else env.medir(que) if op == "medir" else env.calibrar() if op == "calibrar" else env.aplicar(que)
    return env


class Buscador(unittest.TestCase):
    def test_contiene_el_mundo_real_y_los_demas_dan_los_mismos_datos(self):
        otros = 0
        for s in SEMILLAS:
            m = A.mundo(s); env, _, _ = A.explicador(m); cs = compatibles(env, m.u); h = m.historia
            self.assertTrue(any(all(c.agua[t] * m.u == x[AGUA] and c.deriva[t] * m.u == x[MEDIDOR] and c.otro[t] * m.u == x[OTRO] for t, x in enumerate(h)) for c in cs), s)
            if not m.calibra: continue                              # ahí el otro medidor puede derivar, y eso no se guarda en el mundo compatible
            for c in cs[:: max(1, len(cs) // 8)]:                   # se construye de verdad y se repiten las mismas operaciones
                n = Azar(s); quieto = {k: v for k, v in m.fallas.items() if k == "fijo"}; a = F(c.nominales[0])
                n.q = {"entrada": a, "desagüe": a + c.falta}; n.fallas = {**quieto, **{k: (d, F(x)) for k, (d, x) in c.fallas.items()}}
                n.v, n.x, n.y, n.t, n.t1, n.historia, n.ajustado = F(2000), n.fallas.get("fijo", (0, F(0)))[1], F(0), 0, None, [], False
                n.inicio = [(0, (n.v + n.x) * n.u)] + n.esperar(n.H); e = repetir(n, env.registro)
                relativo = lambda o: ([v - o[0][0] for v in o[0].values()], [(q, t, v - next(w for p, _, _, w in o[1] if p == q) if q == "patrón" else v) for q, t, _, v in o[1]])
                self.assertEqual(relativo(observado(e, n.u)), relativo(observado(env, m.u)), (s, c.fallas)); otros += c.fallas != {k: v for k, v in m.fallas.items()}
        self.assertGreater(otros, 20)


class Programa(unittest.TestCase):
    def test_una_afirmacion_alterada_nunca_esta_sostenida(self):
        n = 0
        for s in SEMILLAS:
            m = A.mundo(s); env, afirma, _ = A.explicador(m); afirma = [{**a, "valor": a["valor"] + m.u} for a in afirma]
            for _, mal, _ in L.sostenidas(m, env, afirma, compatibles(env, m.u)): self.assertTrue(mal); n += 1
        self.assertGreater(n, 30)

    def test_restar_dos_lecturas_del_patron_siempre_esta_sostenido(self):
        n = 0
        for s in SEMILLAS:
            m = A.mundo(s); env, afirma, _ = A.restar(m)
            for clase, mal, d in L.sostenidas(m, env, [a for a in afirma if a["pregunta"] != OTRO], compatibles(env, m.u)): self.assertFalse(mal, (s, d)); n += 1
        self.assertGreater(n, 30)

    def test_ritmo_y_alcance_distinguen_los_dos_casos(self):
        class M: u = F(1); historia = [{AGUA: F(x)} for x in (2, 2, 1, 3)]
        a = {"pregunta": AGUA, "valor": F(2), "desde": 0, "hasta": 2, "fin": 4, "limite escrito": False}
        self.assertFalse(L.ritmo(M, [a])[0][1]); self.assertTrue(L.ritmo(M, [{**a, "hasta": 4}])[0][1])
        self.assertTrue(L.alcance(M, [a])[0][1]); self.assertFalse(L.alcance(M, [{**a, "limite escrito": True}])[0][1]); self.assertEqual(L.alcance(M, [{**a, "hasta": 4}]), [])


class Examen(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.malo, c.bueno = (L.examinar(SEMILLAS[0], len(SEMILLAS), evaluador=e, imprecisos=0) for e in ("evaluar", "control_evaluador"))

    def test_el_evaluador_de_control_pasa_salvo_en_lo_que_deja_fuera_a_proposito(self):
        self.assertEqual({c for c, (mal, _) in self.bueno["COB-01"]["clases"].items() if mal}, {"hipótesis"})
        self.assertEqual(self.bueno["SIM-01"]["contraejemplos"], 0); self.assertGreater(self.bueno["SIM-01"]["casos"], 60)

    def test_el_original_pasa_las_reglas_que_cumple(self):
        for k in ("JUE-01", "TXT-01"): self.assertEqual(self.malo[k]["contraejemplos"], 0); self.assertGreater(self.malo[k]["casos"], 100)
        self.assertEqual(self.malo["SIM-01"]["clases"]["los dos reciben el mismo dinero"][0], 0); self.assertEqual(L.comparar(self.malo, self.malo, len(SEMILLAS)), {})

    def test_el_evaluador_original_no_pasa(self):
        self.assertTrue(self.malo["COB-01"]["contraejemplos"] and self.malo["SIM-01"]["contraejemplos"])

    def test_cambiar_de_evaluador_no_cambia_lo_que_se_dice_del_programa(self):
        for k in L.SOLO_PROGRAMA: self.assertEqual(self.malo[k], self.bueno[k])


if __name__ == "__main__": unittest.main(verbosity=2)
