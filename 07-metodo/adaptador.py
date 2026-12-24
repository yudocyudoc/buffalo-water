"""Lo único del linter que conoce a los programas de las etapas 05 y 06. Para examinar otro programa, se añade aquí.

Cada programa se convierte en una función  mundo, espera -> (entorno, afirmaciones, extra).  Una afirmación es
    {"tramo", "ultimo", "pregunta", "valor", "desde", "hasta", "fin", "limite escrito"}
«hasta» es el último minuto que dice haber comprobado y «fin» el último del tramo del que habla."""
from fractions import Fraction as F
import evaluar as E
import explicador as X
import explicar as V
from entorno import Entorno, SinFondos
from mundos_azar import Azar

AGUA, MEDIDOR, OTRO = E.PREGUNTAS
FRASES = {AGUA: "el agua", MEDIDOR: "el medidor", OTRO: "sin declarar"}


def de_informe(r):
    """Las afirmaciones de un informe del explicador, con todos sus tramos."""
    out = []
    for k, t in enumerate(r["tramos"]):
        hasta = t["comprobado hasta"] if t["comprobado hasta"] is not None else t["hasta"]
        texto = X.redactar({**r, "tramos": [t], "cambio oculto": False, "dos medidores": None, "en palabras": [], "falta": []}).splitlines()
        for q, v in t["afirma"].items():
            linea = next((l for l in texto if "AFIRMO" in l and FRASES[q] in l), "")
            out.append({"tramo": k, "ultimo": k == len(r["tramos"]) - 1, "pregunta": q, "valor": v, "desde": t["desde"], "hasta": hasta, "fin": t["hasta"], "limite escrito": "comprobado hasta" in linea})
    return out


def escrito(r, env):
    """¿Lo que se lee en el informe es lo que se calculó y lo que se hizo? Devuelve (qué se compara, ¿no coincide?, detalle)."""
    g = lambda x: f"{float(x):g}"; out = []
    for k, t in enumerate(r["tramos"]):
        lineas = X.redactar({**r, "tramos": [t], "cambio oculto": False, "dos medidores": None, "en palabras": [], "falta": []}).splitlines()
        for q, v in t["afirma"].items():
            l = next((l for l in lineas if "AFIRMO" in l and FRASES[q] in l), ""); numero = v == 0 or g(abs(v)) in l.split("(")[0]
            sentido = {AGUA: ("sube" in l, "baja" in l), MEDIDOR: (" +" in l, " -" in l), OTRO: ("una entrada" in l, "una salida" in l)}[q]
            out.append((f"{q}: sentido y cantidad", sentido != (v > 0, v < 0) or not numero, {"calculado": float(v), "escrito": l.strip()}))
        hechas = [x["operacion"][8:] for x in env.registro if x["operacion"].startswith("aplicar") and k and x["minuto"] == float(t["desde"])]
        dicha = [t["accion"]] if t["accion"] and t["accion"] != "no hacer nada" else []; out.append(("acción aplicada", dicha != hechas, {"dice": dicha, "hizo": hechas}))
    out.append(("gasto", r["gasto"] != sum(x["costo"] for x in env.registro if not x["operacion"].startswith("aplicar")), {"dice": r["gasto"], "gastó": float(env.gasto_info)}))
    calla = [q for q in E.PREGUNTAS if q not in r["tramos"][-1]["afirma"]]; ultima = next((l for l in X.redactar(r).splitlines() if l.startswith("NO AFIRMO")), "")
    if not r["cambio oculto"]: out.append(("lo que no pudo saber", [q for q in E.PREGUNTAS if q in ultima] != calla, {"calla": calla, "escrito": ultima}))
    return out


def explicador(m, espera="pronto"):
    env = Entorno(m, m.bolsa); e = X.Explicador(env, espera); r = e.investigar()
    return env, de_informe(r), {"informe": r, "nada raro": not r["cambio oculto"] and not e.algo_raro(), "plan": None if r["cambio oculto"] else e.plan_para([OTRO])}


def accion_de(m):
    """La acción que habría elegido el explicador, para comparar rivales con la misma intervención."""
    env = Entorno(m, m.bolsa); X.Explicador(env, "pronto").investigar()
    return next((x["operacion"][8:] for x in env.registro if x["operacion"].startswith("aplicar")), None)


def _ventana(afirma, a, b):
    return [{"tramo": 0, "ultimo": True, "pregunta": q, "valor": v, "desde": a, "hasta": b, "fin": b, "limite escrito": True} for q, v in afirma.items()]


def restar(m, espera=None):
    """El rival más simple con las mismas herramientas: calibrar, actuar, esperar 2, calibrar y restar. Si alcanza, mide los dos flujos."""
    accion = accion_de(Azar(m.semilla)); env = Entorno(m, m.bolsa); a, h = env.ahora, env.habitual
    if env.costo_calibrar is None: return env, [], {}
    try:
        v = env.calibrar()
        if accion and env.acciones[accion]["cambia"]: env.aplicar(accion)
        env.esperar(2); agua = (env.calibrar() - v) / 2
    except SinFondos: return env, [], {}
    afirma = {AGUA: agua, MEDIDOR: (env.habitual - h) / 2 - agua}
    if env.gasto_info + env.costos["entrada"] + env.costos["desagüe"] <= env.presupuesto: afirma[OTRO] = agua - env.medir("entrada") + env.medir("desagüe")
    return env, _ventana(afirma, a, env.ahora), {}


def confiado(m, espera=None):
    """No investiga: cree al medidor y da por hecho que todo está declarado."""
    accion = accion_de(Azar(m.semilla)); env = Entorno(m, m.bolsa); a, h = env.ahora, env.habitual
    if accion and env.acciones[accion]["cambia"]: env.aplicar(accion)
    try: env.esperar(2)
    except SinFondos: return env, [], {}
    return env, _ventana({AGUA: (env.habitual - h) / 2, MEDIDOR: F(0), OTRO: F(0)}, a, env.ahora), {}


def vigilar(m, espera=None):
    """«Restar y vigilar», el rival de la etapa 06. Solo si `contraste.py` está en la carpeta."""
    import contraste
    accion = accion_de(Azar(m.semilla)); env = Entorno(m, m.bolsa)
    if env.costo_calibrar is None: return env, [], {}
    try: afirma, a, b = contraste.vigilar(env, accion)
    except SinFondos: return env, [], {}
    return env, _ventana(afirma, a, b), {}


PROGRAMAS = {"explicador": explicador, "restar": restar, "confiado": confiado, "vigilar": vigilar}


def mundo(s, clase=Azar):
    m = clase(s); m.semilla = s; return m


# ---------- el evaluador, visto como una caja: entra un informe y sale un juicio
def calificar(s, informe, registro, evaluador=E):
    """Pasa por `evaluador.una` un informe ya escrito. Las operaciones se repiten para que la historia del mundo sea la misma."""
    def repetir(self):
        for x in registro:
            op, _, que = x["operacion"].partition(" ")
            self.env.esperar(int(que)) if op == "esperar" else self.env.medir(que) if op == "medir" else self.env.calibrar() if op == "calibrar" else self.env.aplicar(que)
        return informe
    original = X.Explicador.investigar; X.Explicador.investigar = repetir
    try: return evaluador.una((s, "pronto"))[2]
    finally: X.Explicador.investigar = original


class ConOtroNombre:
    """El explicador, presentado al evaluador como si fuera el Buffalo anterior."""
    def __init__(self, env, _): self.x = X.Explicador(env, "pronto")
    def correr(self): self.x.investigar(); self.i = self.x.i


def por_la_otra_puerta(s, evaluador=E):
    original = V.Explicador; V.Explicador = ConOtroNombre
    try: return evaluador.una((s, "anterior"))[2]
    finally: V.Explicador = original


def dinero_recibido(s, puerta, evaluador=E):
    """Con cuánto presupuesto se presenta el mundo a cada programa."""
    visto, original = [], evaluador.Entorno
    def espia(m, presupuesto): visto.append(presupuesto); return original(m, presupuesto)
    evaluador.Entorno = espia
    try: por_la_otra_puerta(s, evaluador) if puerta == "anterior" else evaluador.una((s, puerta))
    finally: evaluador.Entorno = original
    return visto
