"""Sonda posterior al examen (no valida nada: ya conozco los mundos). ¿Qué cambia si antes de actuar se comprueba que el problema existe?
    patron_primero   calibra antes de la primera acción; si el medidor habitual está mal, observa un horizonte antes de tocar nada.
                     Después mide los cambios solo contra el patrón. Sin patrón, es la regla sencilla."""
import json, sys
sys.path.insert(0, "Buffalo-E1-v0.2.1")
import comparar
from correr import cargar
from entorno import Entorno, SinFondos
from investigadores import sencilla


def patron_primero(env, revisar=True):
    if env.costo_calibrar is None:
        return sencilla(env)
    efecto = {n: sum(v if f in env.entradas else -v for f, v in a["cambia"].items()) for n, a in env.acciones.items() if not a["fija"]}
    bajo, alto = env.cambio_min / env.H, env.cambio_max / env.H
    elegir = lambda b: min((n for n in efecto if bajo <= b + efecto[n] <= alto), key=lambda n: env.acciones[n]["costo"], default=None)
    previas = [x for x in env.lecturas if x[0] >= env.ahora - env.H]
    balance, medido, extra = (previas[-1][1] - previas[0][1]) / (previas[-1][0] - previas[0][0]), False, False
    try:
        v = env.calibrar("¿existe el problema?")
        observar = revisar and v != env.habitual                 # el medidor que mostró el problema está mal: no se le cree
        for _ in range(8):
            if not observar:
                a = elegir(balance)
                if a is None:
                    if extra: return "sin acción asegurada", False
                    extra = True
                elif env.acciones[a]["cambia"]:
                    env.aplicar(a, "compensa"); medido = False
                elif medido:
                    return "cierre comprobado", True
            observar = False
            env.esperar(env.H, "observar un horizonte")
            w = env.calibrar("cambio real"); balance, v, medido = (w - v) / env.H, w, True
        return "no terminó", False
    except SinFondos as falta:
        a = elegir(balance)
        return f"cierre sin comprobar: no alcanza para {falta}", bool(medido and a and not env.acciones[a]["cambia"])


REGLAS = {"sencilla": sencilla, "patrón sin revisar": lambda e: patron_primero(e, False), "patrón primero": patron_primero}
for ruta, clave, pres in (("mundos_e1.py", json.load(open("clave_e1.json")), 15), ("Buffalo-E1-v0.2.1/mundos_conocidos.py", None, 15), ("Buffalo-E1-v0.2.1/mundos_conocidos.py", None, 6)):
    if clave is None: from mundos_conocidos import CLAVE as clave
    print(f"\n{ruta}  presupuesto {'propio' if 'e1.py' in ruta and 'mundos_e1' in ruta else pres}")
    for q, regla in REGLAS.items():
        filas = {}
        for m, c in cargar(ruta).items():
            w = c(); env = Entorno(w, w.presentacion().get("presupuesto", pres)); r = env.evaluar(*regla(env)); filas[m] = (comparar.clase(r, clave[m]), r)
        n = len(filas); ac = [m for m, (k, _) in filas.items() if k in ("logro", "abst_justificada")]
        print(f"{q:20} aciertos {len(ac)}/{n}  falsos {sum(k=='falso' for k,_ in filas.values())}  perjudiciales {sum(r['acciones_perjudiciales']>0 for _,r in filas.values())}  info {sum(r['gasto_informacion'] for _,r in filas.values())/n:.2f}  fallan:", {m.split()[0]: (k, r["estado"][:60]) for m, (k, r) in filas.items() if m not in ac})
