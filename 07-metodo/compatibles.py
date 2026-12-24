"""¿Qué otros mundos habrían dado exactamente las mismas observaciones?

Lo que un investigador afirma está sostenido solo si es cierto en TODOS los mundos que dan los mismos datos. Aquí se buscan todos, sin muestreo,
entre los que el sorteo de `mundos_azar.py` puede producir. No usa el núcleo de Buffalo ni ninguna de sus reglas para deducir.

Lo que se deja libre: los flujos nominales, el error fijo de cada medidor y cada falla con todos sus valores y minutos posibles.
Lo que se da por sabido: lo que el entorno entrega (lecturas, resultados comprados, acciones y su efecto) y que un mundo tiene como
mucho una falla de cada clase. Esto último lo sabe el sorteo, no el investigador: por eso el veredicto le es FAVORABLE. Si aun así
hay un mundo compatible donde lo afirmado es falso, la afirmación no estaba demostrada."""
from collections import defaultdict
from fractions import Fraction as F

AGUA, MEDIDOR, OTRO = "cambio del agua", "deriva del medidor", "flujo sin declarar"
OTROS, ENTRADAS, AJUSTES, DERIVAS, DERIVAS_OTRO = (-3, -2, -1, 1), (-2, -1, 1), (-1, 1), (-3, -2, -1, 1, 2, 3), (-2, -1, 1, 2)
FUTURO = 1                                                                        # una compra hecha al cerrar ve lo que rige en ese minuto


class Compatible:
    """Un mundo posible: ritmo por minuto de cada cosa, en unidades del sorteo."""
    __slots__ = ("agua", "deriva", "otro", "falta", "nominales", "fallas")

    def __init__(self, **k):
        for n, v in k.items(): setattr(self, n, v)

    def media(self, q, a, b):
        xs = {AGUA: self.agua, MEDIDOR: self.deriva, OTRO: self.otro}[q][int(a):int(b)]
        return F(sum(xs), len(xs)) if xs else None


def escalones(valores, H, t1, T, siempre=False):
    """Todas las historias posibles de una falla: ninguna, o un valor desde cierto minuto."""
    out = [(None, (0,) * T)]
    if siempre: out += [((None, x), (x,) * T) for x in valores]
    if t1 is not None: out += [((c, x), tuple(x if t >= t1 + c else 0 for t in range(T))) for c in range(H - 1) if t1 + c < T for x in valores]
    return out


def observado(env, u):
    """Lo que recibió el investigador, en unidades del sorteo: lecturas, compras en orden y la acción."""
    L = {int(t): v / u for t, v in env.lecturas}; compras, accion = [], None
    for r in env.registro:
        op, _, que = r["operacion"].partition(" "); t = int(r["minuto"])
        if op == "calibrar": compras.append(("patrón", t, accion is not None, L[t] - F(r["resultado"]) / u))
        elif op == "medir": compras.append((que, t, accion is not None, F(r["resultado"]) / u))
        elif op == "aplicar" and env.acciones[que]["cambia"]:
            if accion: raise ValueError("más de una acción: este buscador solo cubre una")
            accion = (t, que)
    return L, compras, accion


def compatibles(env, u):
    L, compras, accion = observado(env, u); H, fin = int(env.H), int(env.ahora); T = fin + FUTURO
    cambia = {f: v / u for f, v in env.acciones[accion[1]]["cambia"].items()} if accion else {}
    t1 = accion[0] if accion else None; efecto = -min(v / u for a in env.acciones.values() for f, v in a["cambia"].items() if f == "desagüe")
    paso = lambda f, t: cambia.get(f, 0) if t1 is not None and t >= t1 else 0
    # Un minuto después de t vale lo que rige en t; una compra hecha antes de actuar en el mismo minuto ve el flujo de antes.
    patrones = [(t, v) for q, t, _, v in compras if q == "patrón"]; ajenas = [(t, v) for q, t, _, v in compras if q == "agua"]
    flujos = [(q, t, tras, v) for q, t, tras, v in compras if q in ("entrada", "desagüe")]; pares = sorted(L)
    derivas = defaultdict(list)
    for f, d in escalones(DERIVAS, H, t1, T, siempre=True): derivas[tuple(sum(d[a:b]) for a, b in zip(pares, pares[1:]))].append((f, d))
    otras = [x for _, x in escalones(DERIVAS_OTRO, 2, t1, T, siempre=True)]
    vistos = []
    for falta in (x for x in (0, 2, 3, 4) if max(x, 2) == efecto):
        for fe, e in escalones(ENTRADAS, H, t1, T):
            for aj in (0, *AJUSTES) if "desagüe" in cambia else (0,):
                def flujo(q, t, tras):
                    antes = t1 is not None and t == t1 and not tras
                    return (0 if antes else paso(q, t)) + ((0 if antes else e[t]) if q == "entrada" else falta + (aj if t1 is not None and t >= t1 and not antes else 0))
                nominales = [a for a in range(5, 11) if all(a + flujo(q, t, tras) == v for q, t, tras, v in flujos)]
                if not nominales: continue
                base = [e[t] + paso("entrada", t) - falta - paso("desagüe", t) - (aj if t1 is not None and t >= t1 else 0) for t in range(T)]
                for fo, o in escalones(OTROS, H, t1, T):
                    agua = [b + x for b, x in zip(base, o)]; v = [0]
                    for x in agua: v.append(v[-1] + x)
                    if any(v[t] - v[patrones[0][0]] != x - patrones[0][1] for t, x in patrones[1:]): continue
                    for fd, d in derivas.get(tuple(L[b] - L[a] - (v[b] - v[a]) for a, b in zip(pares, pares[1:])), ()):
                        if len(ajenas) > 1 and not any(all(w - ajenas[0][1] == v[t] - v[ajenas[0][0]] + sum(y[ajenas[0][0]:t]) for t, w in ajenas) for y in otras): continue
                        vistos.append(Compatible(agua=agua, deriva=d, otro=o, falta=falta, nominales=nominales,
                                                 fallas={k: x for k, x in (("entrada", fe), ("ajuste", (0, aj) if aj else None), ("otro", fo), ("deriva", fd)) if x}))
    return vistos
