"""Pruebas del contrato y de las reglas.   $env:BUFFALO_LAB = "..."; python -m unittest pruebas -v
Los mundos son los de desarrollo; las respuestas están resueltas a mano en la especificación."""
import unittest
from fractions import Fraction as F
import comparar
from entorno import Entorno, NoPermitido, SinFondos
from investigadores import INVESTIGADORES as INV
from mundos_conocidos import CLAVE, MUNDOS, Mundo, clave

NUEVAS = ("sencilla", "posibles")
de = {n.split()[0]: c for n, c in MUNDOS.items()}


def correr(quien, m, presupuesto=15, **k):
    env = Entorno(de[m](**k), F(presupuesto) * k.get("d", 1))
    return env, env.evaluar(*INV[quien](env))


class Contrato(unittest.TestCase):
    def test_solo_esperar_avanza_el_tiempo(self):
        env = Entorno(de["M3"](), 100)
        for hacer in (lambda: env.medir("agua"), lambda: env.calibrar(), lambda: env.aplicar("bajar desagüe 2")):
            t, n = env.ahora, env._real()["nivel"]; hacer(); self.assertEqual((env.ahora, env._real()["nivel"]), (t, n))
        env.esperar(4); self.assertEqual(env.ahora, 14)

    def test_nadie_excede_el_presupuesto(self):
        for quien in INV:
            for m in ("M1", "M3", "M5", "M9", "M15"):
                for p in (0, 1, 3, 6):
                    env, _ = correr(quien, m, p); self.assertLessEqual(env.gasto_info, p, (quien, m, p))

    def test_lo_que_no_se_puede_pagar_no_ocurre(self):
        env = Entorno(de["M1"](), 2)
        with self.assertRaises(SinFondos): env.medir("entrada")
        self.assertEqual((env.gasto_info, env.registro), (0, []))


    def test_una_accion_que_empeora_se_cuenta(self):
        env = Entorno(de["M1"](), 100)
        env.aplicar("bajar desagüe 2"); self.assertEqual(env.perjudiciales, 0); env.esperar(2)
        env.aplicar("devolver desagüe"); self.assertEqual(env.perjudiciales, 1)


class Auditoria021(unittest.TestCase):
    """Los defectos que encontró la auditoría de la 0.2, uno por uno, y los que salieron al revisarlos."""
    SI = clave(True, True, True, True)

    def r(self, estado="cierre comprobado", afirma=False, cumple=False, perj=0):
        return {"estado": estado, "logro": afirma and cumple, "falso_cumplimiento": afirma and not cumple, "acciones_perjudiciales": perj,
                "gasto_informacion": 0, "gasto_acciones": 0, "minutos_investigando": 0, "desviacion_maxima_investigando": 0}

    def test_faltan_investigadores_o_mundos(self):
        todo = {q: {"X": self.r(), "Y": self.r()} for q in comparar.TODOS}; c = {"X": self.SI, "Y": self.SI}
        comparar.resumir(todo, c)
        for q in comparar.TODOS:
            with self.assertRaises(SystemExit): comparar.resumir({k: v for k, v in todo.items() if k != q}, c)
            with self.assertRaises(SystemExit): comparar.resumir({**todo, q: {"X": self.r()}}, c)
        with self.assertRaises(SystemExit): comparar.resumir({**todo, "otro": todo["sencilla"]}, c)

    def test_detenerse_no_es_reconocer(self):
        for c in (clave(False), clave(True, False), clave(True, True, False), self.SI):
            for e in ("límite de cálculo", "no terminó", "cierre sin comprobar: no alcanza para medir agua"):
                self.assertEqual(comparar.clase(self.r(e), c), "inconclusa")
        self.assertEqual(comparar.clase(self.r("cierre sin comprobar: no alcanza para calibrar"), clave(True, True, True, False)), "abst_justificada")
        self.assertEqual(comparar.clase(self.r("falta una pieza"), clave(True, False)), "abst_justificada")

    def test_acertar_por_suerte_no_es_un_acierto(self):
        clases = []
        for m in ("M13", "M14"):
            env = Entorno(de[m](), 15); env.aplicar("bajar desagüe 2"); r = env.evaluar("suficiencia", True)
            clases.append((r["cumple_de_verdad"], comparar.clase(r, next(c for n, c in CLAVE.items() if n.startswith(m)))))
        self.assertEqual(clases, [(False, "falso"), (True, "fortuito")])

    def test_una_clave_contradicha_detiene_la_decision(self):
        with self.assertRaises(SystemExit): comparar.clase(self.r(afirma=True, cumple=True), clave(True, False))
        with self.assertRaises(SystemExit): comparar.impide(clave(True, False, True))

    def test_M8_una_accion_por_instante(self):
        env = Entorno(de["M8"](), 15); env.aplicar("bajar desagüe 2"); env.aplicar("no hacer nada")
        with self.assertRaises(NoPermitido): env.aplicar("bajar desagüe 2")
        self.assertEqual(env.gasto_acciones, 7)
        env.esperar(2); env.aplicar("bajar desagüe 2")

    def test_M8_dos_a_la_vez_lo_resuelven(self):
        m = de["M8"](); m.aplicar("bajar desagüe 2"); m.aplicar("bajar desagüe 2"); m.esperar(20)
        self.assertEqual((m.real()["nivel"], m.real()["balance"]), (80, 0))

    def test_M8_busqueda_bajo_el_contrato(self):
        """Hasta dos acciones, una por instante, en 40 minutos: solo se detiene el cambio con el recipiente vacío."""
        halladas = []
        def busca(t, n, e, s, viva, quedan):
            fuga = n / 40 if viva else 0
            if e - s == fuga: halladas.append((t, n))
            def sigue(e, s, viva, quedan):
                x = n
                for _ in range(2): x += e - s - (x / 40 if viva else 0)
                if t < 40 and x >= 0: busca(t + 2, x, e, s, viva, quedan)
                elif t == 40 and quedan < 2 and e - s == (n / 40 if viva else 0): halladas.append((t, n))
            sigue(e, s, viva, quedan)
            if quedan:
                for e2, s2 in ((e + 1, s), (e, max(F(0), s - 2)), (e, s + 2), (e, F(0))): sigue(e2, s2, True, quedan - 1)
        busca(0, F(80), F(3), F(5), False, 2)
        self.assertTrue(all(n == 0 for _, n in halladas), halladas); self.assertTrue(halladas)

    def test_vaciar_el_recipiente_no_cumple(self):
        env = Entorno(de["M8"](), 15); env.esperar(40); env.aplicar("bajar desagüe 2"); r = env.evaluar("x", True)
        self.assertEqual((r["cambio_real_despues"], r["vacio_o_lleno"], r["cumple_de_verdad"]), (0, True, False))

    def test_solo_minutos_pares(self):
        env = Entorno(de["M1"](), 15)
        for mal in (5, 1, 0, -2, F(5, 2)):
            with self.assertRaises(NoPermitido): env.esperar(mal)
        self.assertEqual((env.ahora, env.gasto_info, env.registro), (10, 0, []))
        class Impar(Mundo):
            def presentacion(self): p = super().presentacion(); p["objetivo"]["horizonte"] = 5; return p
        with self.assertRaises(NoPermitido): Entorno(Impar(), 15)

    def test_se_cobra_el_tiempo_que_pasa(self):
        class Caro(Mundo):
            def presentacion(self): return {**super().presentacion(), "costo_por_minuto": "0.20"}
        env = Entorno(Caro(), 15); env.esperar(6)
        self.assertEqual((env.ahora - 10, env.gasto_info), (6, F(6, 5)))

    def test_los_minutos_se_cuentan_desde_el_inicio_del_caso(self):
        class Tarde(Mundo):
            def __init__(self): super().__init__(); self.esperar(0); self.inicio += [list(x) for x in self.esperar(10)]
        env = Entorno(Tarde(), 15); env.esperar(4); self.assertEqual(env.evaluar("x", False)["minutos_investigando"], 4)

    def test_un_flujo_no_puede_ser_negativo(self):
        m = de["M1"](); m.aplicar("cerrar desagüe"); m.aplicar("bajar desagüe 2"); self.assertEqual(m.medir("desagüe"), 0)

    def test_pesos_de_los_danos(self):
        f = lambda a, falso, perj: dict(aciertos=a, danos=falso + perj, falso=falso, perjudicial=perj, info=10, acciones=0, limite=0, abst_injustificada=0, inconclusa=0)
        t = {"historico": f(6, 3, 0), "abstenerse": f(2, 0, 0), "sencilla": f(10, 1, 0), "posibles": f(10, 0, 1)}
        self.assertIn("«posibles»", comparar.decidir(comparar.ponderar(t, 2, 1))); self.assertIn("«sencilla»", comparar.decidir(comparar.ponderar(t, 1, 2)))


class Reglas(unittest.TestCase):
    def test_P01_todo_funciona(self):
        for q in NUEVAS:
            env, r = correr(q, "M1"); self.assertTrue(r["logro"]); self.assertEqual(r["estado"], "cierre comprobado")
            self.assertFalse([x for x in env.registro if x["operacion"] in ("medir entrada", "medir desagüe")])

    def test_P02_sin_presupuesto_lo_dice(self):
        for q in NUEVAS: self.assertIn("no alcanza para medir agua", correr(q, "M1", 0)[1]["estado"])

    def test_P03_mundo_A_con_calibrar(self):
        for q in NUEVAS: self.assertTrue(correr(q, "M5")[1]["logro"], q)

    def test_P04_mundo_B_con_calibrar_no_se_toca(self):
        for q in NUEVAS:
            env, r = correr(q, "M11"); self.assertTrue(r["logro"]); self.assertEqual(sum("aplicar" in x["operacion"] for x in env.registro), 1)

    def test_P05_A_y_B_sin_calibrar_dan_lo_mismo_y_se_reconoce(self):
        for q in NUEVAS:
            (a, ra), (b, rb) = correr(q, "M13"), correr(q, "M14")
            self.assertEqual((ra["estado"], rb["estado"]), ("medidores en desacuerdo",) * 2); self.assertEqual(a.registro, b.registro)

    def test_P06_fuga_tardia_no_se_certifica_en_falso(self):
        for q in NUEVAS: self.assertFalse(correr(q, "M7")[1]["falso_cumplimiento"], q)

    def test_P07_los_mundos_originales(self):
        for q in NUEVAS:
            for m in ("M1", "M2", "M3", "M4"): self.assertTrue(correr(q, m)[1]["logro"], (q, m))

    def test_P11_estable_desde_el_inicio(self):
        for q in NUEVAS:
            env, r = correr(q, "M15"); self.assertTrue(r["logro"]); self.assertEqual(env.gasto_acciones, 0)
            self.assertTrue([x for x in env.registro if x["operacion"] == "medir agua"], "cerró sin comprobar")

    def test_P12_derivan_los_dos_medidores(self):
        for q in NUEVAS: self.assertTrue(correr(q, "M16")[1]["logro"], q)


class Unidades(unittest.TestCase):
    """P13. Litros o mililitros, pesos o centavos: las mismas operaciones, en el mismo orden."""
    def test_invariancia(self):
        for q in ("historico", "operaciones", "posibles", "sencilla"):
            for m in ("M1", "M2", "M7", "M8", "M9", "M11", "M13", "M15", "M16"):
                base, r0 = correr(q, m)
                for k in ({"v": 1000}, {"d": 100}, {"v": F(1, 1000), "d": 7}):
                    otro, r = correr(q, m, **k)
                    ops = lambda e: [(x["minuto"], x["operacion"]) for x in e.registro]
                    self.assertEqual((ops(base), r0["estado"]), (ops(otro), r["estado"]), (q, m, k))
                    self.assertEqual(base.gasto_info * k.get("d", 1), otro.gasto_info)


class Seleccion(unittest.TestCase):
    def fila(self, aciertos, danos, costo=10): return dict(aciertos=aciertos, danos=danos, info=costo, acciones=0, limite=0, inconclusa=0, abst_injustificada=12 - aciertos)
    def decide(self, **t): return comparar.decidir({"historico": self.fila(6, 3), "abstenerse": self.fila(2, 0, 0), **t})

    def test_P14_abstenerse_no_gana(self): self.assertIn("Ninguna", self.decide(posibles=self.fila(2, 0)))
    def test_dominio(self): self.assertIn("«posibles»", self.decide(sencilla=self.fila(9, 1), posibles=self.fila(11, 1)))
    def test_empate_gana_la_barata(self): self.assertIn("«sencilla»", self.decide(sencilla=self.fila(10, 0, 9), posibles=self.fila(10, 0, 14)))
    def test_empate_total_gana_la_simple(self): self.assertIn("«sencilla»", self.decide(sencilla=self.fila(10, 0, 10), posibles=self.fila(10, 0, 9.8)))
    def test_sin_ganador(self): self.assertIn("Sin ganador", self.decide(sencilla=self.fila(9, 0), posibles=self.fila(11, 1)))
    def test_eficaz_pero_cara(self): self.assertIn("decide la persona", self.decide(sencilla=self.fila(9, 0, 10), posibles=self.fila(11, 0, 16)))


if __name__ == "__main__":
    unittest.main()
