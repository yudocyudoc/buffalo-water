"""Ensayo mecánico: los mundos conocidos con las condiciones del examen. No evalúa a nadie: solo busca caídas."""
from fractions import Fraction as F
from mundos_conocidos import MUNDOS as M, Mundo
def con(base, presupuesto, minuto, margen=None, nombre=None, sin_tope=False, tarde=False, calib=True):
    class X(base):
        calibrable = calib and base.calibrable
        def __init__(s):
            super().__init__()
            if tarde: s.inicio += [list(x) for x in s.esperar(4)]
        def presentacion(s):
            p = super().presentacion(); p["presupuesto"] = presupuesto; p["costo_por_minuto"] = minuto
            if margen: p["objetivo"]["cambio_min"], p["objetivo"]["cambio_max"] = margen
            if sin_tope: p["capacidad"] = None
            if nombre: p["acumulacion"] = nombre; p["costos"] = {nombre if k == "agua" else k: v for k, v in p["costos"].items()}
            return p
        def medir(s, q): return super().medir("agua" if q == nombre else q)
    return X
k = {n.split()[0]: c for n, c in M.items()}
class Dos(Mundo):                      # dos entradas; una acción fija; precios decimales
    def __init__(s):
        super().__init__()
        s.ACC = {**s.ACC, "abrir toma": ("6.50", {"toma": 1}, {})}
    def presentacion(s):
        p = super().presentacion(); p["entradas"] = ["entrada", "toma"]; p["costos"]["toma"] = "2.50"; p["presupuesto"] = 15; p["costo_por_minuto"] = "0.20"
        p["acciones"]["abrir toma"] = {"costo": "6.50", "cambia": {"toma": 1}, "fija": {}}; return p
    def aplicar(s, a):
        if a == "abrir toma": s.q["toma"] = s.q.get("toma", F(0)) + 1; s.t1 = s.t if s.t1 is None else s.t1; s.primera = s.primera or {"toma": 1}; return
        super().aplicar(a)
    def medir(s, q): return s.q.get("toma", F(0)) if q == "toma" else super().medir(q)
    def esperar(s, m):
        out = []
        for _ in range(m):
            s.n += s.q.get("toma", F(0)); out += super().esperar(1)
        return out
    def real(s): r = super().real(); r["balance"] += s.q.get("toma", F(0)); return r
MUNDOS = {}
for m in ("M1","M3","M5","M7","M8","M13","M15"):
    MUNDOS[f"{m} $6 pagada"] = con(k[m], 6, "0.20")
MUNDOS |= {"M5 $15 pagada": con(k["M5"], 15, "0.20"), "M3 margen": con(k["M3"], 15, "0.20", ("-5", "2.5")), "M2 nombre": con(k["M2"], 6, 0, None, "aceite"),
  "M4 sin tope": con(k["M4"], 15, 0, None, None, True), "M9 tarde": con(k["M9"], 6, "0.20", None, None, False, True), "M9 sin calibrar": con(k["M9"], 6, 0, calib=False), "D dos entradas": Dos}
