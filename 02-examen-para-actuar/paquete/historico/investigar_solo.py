"""Sonda exploratoria: ¿qué pasa si Buffalo elige cada paso, sin guion?

No modifica el núcleo. Un bucle externo le pregunta a `cierre` y `decidir` qué falta y obedece. El mundo solo responde a lo pedido.
Desde la raíz de buffalo-lab (PR 29):   python investigar_solo.py

No es un examen: los mundos, los precios y este bucle los escribió la misma mano, con el código a la vista.
"""
from fractions import Fraction as F
from multiprocessing import Pool
import json, os, signal, sys, time
sys.path.insert(0, os.getcwd())
sys.stdout.reconfigure(encoding="utf-8")
from prototipos.nivel0.cierre import cierre
from prototipos.nivel0.nucleo import Accion, Investigacion, Objetivo, Sistema
from prototipos.nivel0.relato import contar

COSTOS = {"agua": 1, "entrada": 3, "desagüe": 5}
ACCIONES = {"no hacer nada": Accion(0), "subir entrada 1": Accion(5, cambia={"entrada": 1}), "bajar desagüe 2": Accion(7, cambia={"desagüe": -2}),
            "devolver desagüe": Accion(7, cambia={"desagüe": 2}), "cerrar desagüe": Accion(4, fija={"desagüe": 0})}
OBJETIVO = Objetivo(0, 0, 10)
PRESUPUESTO, TURNOS = 60, 12
LIMITE = 240        # segundos por investigación


class Mundo:
    """Entran 3 y salen 5. Al aplicar la primera acción ocurre lo oculto. `fuga(nivel, minutos desde la acción)` es agua por minuto."""
    def __init__(self, fuga=None, deriva=0, provocada=False):
        self.fuga, self.deriva, self.provocada = fuga or (lambda nivel, m: 0), deriva, provocada
        self.nivel, self.error, self.t, self.q = F(100), F(0), 0, {"entrada": F(3), "desagüe": F(5)}
        self.primera, self.desde, self.activa = None, None, False

    def perdida(self):
        return F(self.fuga(self.nivel, self.t - self.desde)) if self.activa else F(0)

    def pasar(self, minutos):
        for _ in range(minutos):
            self.nivel += self.q["entrada"] - self.q["desagüe"] - self.perdida()
            self.error += self.deriva if self.primera else 0
            self.t += 1
        return self.t, self.nivel + self.error

    def intervenir(self, a):
        for f in self.q:
            self.q[f] = F(a.fija.get(f, self.q[f] + a.cambia.get(f, 0)))
        if self.primera is None and a.toca:
            self.primera, self.desde, self.activa = a, self.t, True
        elif self.primera and self.provocada and a.deshace(self.primera):
            self.activa = False

    def medir(self, que):
        return self.nivel if que == "agua" else self.q[que]


MUNDOS = {
    "M1 funciona": lambda: Mundo(),
    "M2 medidor deriva": lambda: Mundo(deriva=-1),
    "M3 fuga provocada": lambda: Mundo(lambda n, m: 1, provocada=True),
    "M4 fuga independiente": lambda: Mundo(lambda n, m: 1),
    "M5 deriva y fuga se tapan": lambda: Mundo(lambda n, m: 1, deriva=1),
    "M6 deriva y fuga se suman": lambda: Mundo(lambda n, m: 1, deriva=-1),
    "M7 fuga tardía (min 8)": lambda: Mundo(lambda n, m: 1 if m >= 8 else 0),
    "M8 fuga según el nivel": lambda: Mundo(lambda n, m: n / 40),
}


def investigar(mundo, proposito, modo="buffalo", linea_base=False, rastro=None):
    i = Investigacion(Sistema("agua", ["entrada"], ["desagüe"], COSTOS, ACCIONES, 200), [(0, mundo.nivel)] + [mundo.pasar(2) for _ in range(5)])
    pasos, gasto, fin = [] if rastro is None else rastro, 0, None

    def medir(q):
        nonlocal gasto
        i.medir(q, mundo.medir(q)); gasto += COSTOS[q]; pasos.append(f"medir {q}")

    def aplicar(a, por):
        nonlocal gasto
        i.aplicar(a); mundo.intervenir(ACCIONES[a]); gasto += ACCIONES[a].costo
        for _ in range(3):
            i.leer(*mundo.pasar(2))
        pasos.append(f"{por}: {a}")

    if linea_base:
        medir("entrada")
    empieza = time.time()
    for _ in range(TURNOS):
        if time.time() - empieza > LIMITE:
            fin = f"más de {LIMITE} s de cálculo"; break
        if gasto > PRESUPUESTO:
            fin = "presupuesto"; break
        intervino = len(i.tramos) > 1
        if modo == "medir todo" and (not i.medidas or i.medidas[-1][2] != i.ahora):
            for q in COSTOS:
                medir(q)
        c = cierre(i, OBJETIVO)
        if c["actuar"]["razones"] == ["insuficiencia estructural"]:
            fin = "insuficiencia estructural"; break
        if intervino and proposito == "explicar" and (p := c["explicar"]["pendiente"]):
            if "medir" in p:
                medir(min(p["medir"], key=COSTOS.get))
            else:
                aplicar(p["probar"][0], "probar")
            continue
        if intervino and proposito == "explicar":
            fin = "; ".join(c["explicar"]["razones"]); break
        if p := c["actuar"]["pendiente"]:
            medir(min(p["medir"], key=COSTOS.get)); continue
        d = i.decidir(OBJETIVO)
        if not d.acciones:
            fin = "ninguna acción asegurada: " + "; ".join(c["actuar"]["razones"]); break
        if d.acciones[0] == "no hacer nada":
            fin = "; ".join(c["actuar"]["razones"]); break
        aplicar(d.acciones[0], "aplicar")
    r = {"pasos": pasos, "gasto": gasto, "cierre": fin or "turnos", "explicaciones": [contar(i, e) for e in i.explicaciones()],
         "alternativas_declaradas": len(i.alternativas())}
    antes = mundo.nivel
    mundo.pasar(10)
    r["cambio_real_en_los_10_min_siguientes"] = float(mundo.nivel - antes)
    return r


MODOS = {"actuar": ("actuar",), "actuar midiendo todo": ("actuar", "medir todo"), "explicar": ("explicar",),
         "explicar con línea base": ("explicar", "buffalo", True)}

def una(clave):
    nombre, modo = clave
    def tarde(*_):
        raise TimeoutError(f"más de {LIMITE} s de cálculo")
    if hasattr(signal, "SIGALRM"):              # en Windows no existe: ahí el límite se revisa entre un paso y otro
        signal.signal(signal.SIGALRM, tarde); signal.alarm(LIMITE)
    t, rastro = time.time(), []
    try:
        r = investigar(MUNDOS[nombre](), *MODOS[modo], rastro=rastro)
    except Exception as e:
        r = {"error": f"{type(e).__name__}: {e}", "pasos": rastro}
    if hasattr(signal, "SIGALRM"):
        signal.alarm(0)
    return f"{nombre} | {modo}", {**r, "segundos": round(time.time() - t)}


if __name__ == "__main__":
    todo = {}
    with Pool(2) as p:
        for clave, r in p.imap_unordered(una, [(n, m) for m in MODOS for n in MUNDOS]):
            todo[clave] = r
            print(f"\n## {clave}"); print(json.dumps(r, ensure_ascii=False, indent=1), flush=True)
            with open(sys.argv[1] if len(sys.argv) > 1 else "sonda.json", "w", encoding="utf-8") as f:
                json.dump(todo, f, ensure_ascii=False, indent=1)
