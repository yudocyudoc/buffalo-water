"""Los investigadores que compiten. Todos reciben el mismo Entorno. Ninguno modifica el núcleo de Buffalo.

    abstenerse          control: nunca actúa ni afirma nada
    historico           Buffalo de hoy: obedece lo que pide `cierre`; sin espera de comprobación ni calibración
    operaciones         Buffalo + esperar H y calibrar ante un desacuerdo; NO busca resultados que nadie previó
    posibles            lo anterior + regla de resultados posibles (R05 a R07). Es E1 completo
    sencilla            no usa Buffalo
    medir_todo          Buffalo + operaciones, midiéndolo todo en cada novedad
"""
import os, sys
from copy import copy
from fractions import Fraction as F
sys.path.insert(0, os.environ.get("BUFFALO_LAB", os.getcwd()))
from prototipos.nivel0.cierre import cierre
from prototipos.nivel0.nucleo import Accion, Investigacion, Objetivo, Sistema, _separados  # noqa: F401
from prototipos.nivel0.algebra import suma
from prototipos.nivel0.relato import contar
from entorno import SinFondos

DESVIOS = (F(1, 1000), F(1, 10), F(1), F(3))        # en múltiplos de la escala del caso: no dependen de la unidad


class Desacuerdo(Exception):
    pass


class ConPatron(Investigacion):
    """La investigación del nivel 0, más niveles leídos contra un patrón: esos no se pueden poner en duda."""
    def _escribir(self):
        super()._escribir()
        for k, t, v in getattr(self, "patrones", ()):
            expresion, supone = self._nivel(t, k)
            self.ecuaciones.append((suma((1, expresion), (-1, {"": v})), supone))

    def patron(self, v):
        self.patrones = [*getattr(self, "patrones", ()), (len(self.tramos) - 1, self.ahora, v)]
        self._escribir()


def escala_flujo(env):
    """El menor cambio de flujo que el caso considera una acción. Da la escala de lo que importa, en cualquier unidad."""
    return min((abs(v) for a in env.acciones.values() for v in a["cambia"].values() if v), default=max(abs(v) for _, v in env.lecturas) / 100)


class Buffalo:
    def __init__(self, env, operaciones, posibles, todo=False):
        self.env, self.operaciones, self.posibles, self.todo = env, operaciones, posibles, todo
        acciones = {n: Accion(a["costo"], a["cambia"], a["fija"]) for n, a in env.acciones.items()}
        self.i = ConPatron(Sistema(env.nombre_agua, env.entradas, env.salidas, env.costos, acciones, env.capacidad), env.lecturas)
        self.obj = Objetivo(env.cambio_min, env.cambio_max, env.H)
        self.novedad, self.frescas, self.dudoso = env.lecturas[0][0], set(), False      # al empezar, lo observado cuenta
        self.reintentos = 0

    # ---- operaciones
    def esperar(self, minutos, por):
        for t, v in self.env.esperar(minutos, por):
            self.i.leer(t, v)
        self.frescas.clear()

    def sorpresa(self):
        if self.posibles:
            self.novedad = self.env.ahora
            self.frescas.clear()

    def patron(self, por):
        v = self.env.calibrar(por)
        a, b = self.i.vale(self.env.nombre_agua)
        self.i.patron(v)
        self.frescas.add(self.env.nombre_agua)
        if a is None or b is None or not a <= v <= b:
            self.sorpresa(); self.frescas.add(self.env.nombre_agua)

    def medir(self, q, por):
        agua = q == self.env.nombre_agua
        if agua and self.operaciones and self.dudoso and self.env.costo_calibrar is not None:
            return self.patron(por)
        a, b = self.i.vale(q)
        v = self.env.medir(q, por)
        if agua and self.operaciones and v != self.env.habitual:
            return self.desacuerdo(v)
        self.i.medir(q, v); self.frescas.add(q)
        if a is not None and b is not None and not a <= v <= b and self.posibles:
            self.i.medir(q, self.env.medir(q, "repetir")); self.sorpresa(); self.frescas.add(q)

    def desacuerdo(self, v):
        """Dos medidores del agua no coinciden. No se resuelve contando fallas."""
        self.dudoso = True
        if self.env.costo_calibrar is not None:
            return self.patron("los medidores no coinciden")
        antes = v - self.env.habitual
        self.esperar(self.env.H, "ver si el desacuerdo crece")
        w = self.env.medir(self.env.nombre_agua, "ver si el desacuerdo crece")
        if w - self.env.habitual != antes:
            raise Desacuerdo
        self.dudoso = False
        self.i.medir(self.env.nombre_agua, w); self.frescas.add(self.env.nombre_agua)

    # ---- regla de resultados posibles
    def candidatos(self, q):
        e = escala_flujo(self.env)
        agua = q == self.env.nombre_agua
        if agua:
            e *= self.env.H
        a, b = self.i.vale(q)
        tope = self.env.capacidad if agua else None
        if a is not None and a == b:
            vs = [a + s * k * e for k in DESVIOS for s in (-1, 1)]
        else:
            a = a or F(0)
            vs = [a, a + e / 2, a + e, a + 3 * e, a + 5 * e, a + 8 * e] + ([b, (a + b) / 2] if b is not None else [])
        return [v for v in dict.fromkeys(vs) if v >= 0 and (tope is None or v <= tope)]

    def puede_desmentir(self, q):
        antes = self.i.decidir(self.obj).acciones
        patron = q == self.env.nombre_agua and self.dudoso and self.env.costo_calibrar is not None
        for v in self.candidatos(q):
            j = copy(self.i); j.medidas = list(self.i.medidas)
            for _ in range(2):
                j.patron(v) if patron else j.medir(q, v)
                if j.decidir(self.obj).acciones != antes:
                    return True
                if patron:
                    break
        return False

    def precio(self, q):
        return self.env.costo_calibrar if q == self.env.nombre_agua and self.dudoso and self.env.costo_calibrar is not None else self.env.costos[q]

    # ---- el bucle
    def correr(self):
        try:
            return self._correr()
        except SinFondos as falta:
            seguras = self.i.decidir(self.obj).acciones
            quieto = bool(seguras) and not self.env.acciones[seguras[0]]["cambia"] and not self.env.acciones[seguras[0]]["fija"]
            return (f"cierre sin comprobar: no alcanza para {falta}", quieto)
        except Desacuerdo:
            return "medidores en desacuerdo", False

    def _correr(self):
        env, i = self.env, self.i
        for _ in range(40):
            if self.todo and len(self.frescas) < len(env.costos):
                for q in env.costos:
                    if q not in self.frescas:
                        self.medir(q, "medir todo")
                self.frescas |= set(env.costos)
            c = cierre(i, self.obj)
            if "insuficiencia estructural" in c["actuar"]["razones"]:
                return "falta una pieza", False
            if p := c["actuar"]["pendiente"]:
                self.medir(min(p["medir"], key=env.costos.get), "falta para decidir"); continue
            d = i.decidir(self.obj)
            if not d.acciones:
                p = c["explicar"]["pendiente"]
                if self.operaciones and p and "medir" in p:
                    self.medir(min(p["medir"], key=env.costos.get), "ninguna acción es segura"); continue
                if self.operaciones and self.reintentos < 1:
                    self.reintentos += 1
                    self.esperar(env.H, "ninguna acción es segura"); self.medir(env.nombre_agua, "tras esperar"); continue
                return "sin acción asegurada", False
            a = d.acciones[0]
            if env.acciones[a]["cambia"] or env.acciones[a]["fija"]:
                env.aplicar(a, "es la más barata que cumple"); i.aplicar(a)
                self.novedad = env.ahora; self.esperar(6, "leer tras actuar"); continue
            if self.operaciones and env.ahora - self.novedad < env.H:
                self.esperar(env.H - (env.ahora - self.novedad), "observar un horizonte"); continue
            if self.posibles:
                orden = [q for q in sorted(env.costos, key=self.precio) if q not in self.frescas]
                q = next((q for q in orden if self.puede_desmentir(q)), None)
                if q:
                    self.medir(q, "podría desmentir el cierre"); continue
                return "cierre comprobado", True
            return ("cierre comprobado" if self.operaciones and self.todo else "suficiencia"), True
        return "no terminó", False


def sencilla(env):
    """Línea base, actuar, esperar H, volver a medir y compensar. Compara CAMBIOS: un error fijo no importa.

    Si los dos medidores cuentan cambios distintos, calibra. Una calibración vale solo para su instante, así que un cambio
    se da por bueno si sus dos extremos están respaldados: por los dos medidores o por el patrón."""
    agua, efecto = env.nombre_agua, {}
    for n, a in env.acciones.items():
        if not a["fija"]:                                    # fijar un flujo exige conocerlo; esta regla no lo mide
            efecto[n] = sum(v if f in env.entradas else -v for f, v in a["cambia"].items())
    bajo, alto = env.cambio_min / env.H, env.cambio_max / env.H
    elegir = lambda b: min((n for n in efecto if bajo <= b + efecto[n] <= alto), key=lambda n: env.acciones[n]["costo"], default=None)
    previas = [(t, v) for t, v in env.lecturas if t >= env.ahora - env.H]
    balance, conflicto, mas_tiempo = (previas[-1][1] - previas[0][1]) / (previas[-1][0] - previas[0][0]), False, 0
    try:
        base_h, base_o, patron0 = env.habitual, env.medir(agua, "línea base"), None
        verificado = False
        for _ in range(6):
            a = elegir(balance)
            if a is None:
                if mas_tiempo:
                    return "sin acción asegurada", False
                mas_tiempo += 1                              # quizá el cambio empezó a media ventana: observar otra
            elif efecto[a] or env.acciones[a]["cambia"]:
                env.aplicar(a, "compensa el cambio medido"); verificado = False
            elif verificado:
                return "cierre comprobado", True
            env.esperar(env.H, "observar un horizonte")
            h, o = env.habitual, None if conflicto else env.medir(agua, "¿cambió el agua?")
            if not conflicto and h - base_h != o - base_o:
                conflicto = True
                if env.costo_calibrar is None:
                    return "medidores en desacuerdo", False
            if conflicto:
                v = env.calibrar("los medidores cuentan cambios distintos")
                if patron0 is None:                          # el inicio solo está respaldado si ahí coincidían los dos
                    patron0 = base_h if base_h == base_o else None
                balance, verificado = ((v - patron0) / env.H, True) if patron0 is not None else (F(0), False)
                patron0 = v
            else:
                balance, verificado = (h - base_h) / env.H, True
            base_h, base_o = h, o
        return "no terminó", False
    except SinFondos as falta:
        return f"cierre sin comprobar: no alcanza para {falta}", elegir(balance) is not None and not env.acciones[elegir(balance)]["cambia"]


INVESTIGADORES = {
    "abstenerse": lambda env: ("abstención", False),
    "historico": lambda env: Buffalo(env, False, False).correr(),
    "operaciones": lambda env: Buffalo(env, True, False).correr(),
    "posibles": lambda env: Buffalo(env, True, True).correr(),
    "sencilla": sencilla,
    "medir_todo": lambda env: Buffalo(env, True, False, todo=True).correr(),
}
