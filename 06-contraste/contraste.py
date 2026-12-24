"""¿El explicador explica, o basta con calibrar y restar? Compara con reglas sencillas en los mismos mundos y con la misma bolsa.
No modifica el explicador, el evaluador ni sus resultados.      python contraste.py desde cuantos salida.json"""
import json, sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from multiprocessing import Pool
import explicador as X
from entorno import Entorno, SinFondos
from evaluar import PREGUNTAS, juzgar
from investigadores import ConPatron, sencilla
from mundos_azar import Azar
from prototipos.nivel0.algebra import determinada
AGUA, MEDIDOR, OTRO = PREGUNTAS
OPS = ("calibrar", "agua", "entrada", "desagüe")


# ---------- las alternativas: devuelven (lo que afirman, desde, hasta)
def por_la_pendiente(env):
    """La acción más barata que compensa la pendiente que marca el medidor. No usa Buffalo."""
    (a, x), (b, y) = env.lecturas[0], env.lecturas[-1]; m = (y - x) / (b - a)
    efecto = {n: sum(v if f in env.entradas else -v for f, v in d["cambia"].items()) for n, d in env.acciones.items()}
    return min((n for n in efecto if env.cambio_min / env.H <= m + efecto[n] <= env.cambio_max / env.H), key=lambda n: env.acciones[n]["costo"], default=None)

def restar(env, accion, minutos, flujos=True):
    """Calibrar, actuar, esperar, calibrar y restar. Si alcanza, medir los dos flujos y volver a restar."""
    h0, v0, t0 = env.habitual, env.calibrar(), env.ahora
    if accion and env.acciones[accion]["cambia"]: env.aplicar(accion)
    env.esperar(minutos); v1 = env.calibrar(); agua = (v1 - v0) / minutos; restar.ultimo = v1
    afirma = {AGUA: agua, MEDIDOR: (env.habitual - h0) / minutos - agua}
    if flujos and env.gasto_info + env.costos["entrada"] + env.costos["desagüe"] <= env.presupuesto:
        afirma[OTRO] = agua - env.medir("entrada") + env.medir("desagüe")
    return afirma, t0, env.ahora

def vigilar(env, accion):
    """Lo mismo, y después mirar el medidor hasta el horizonte. Si cambia de pendiente, resta de nuevo desde ahí. Al final, otra calibración."""
    puede = lambda c: env.gasto_info + c <= env.presupuesto
    afirma, desde, hasta = restar(env, accion, 2); fin, ancla = desde + env.H, restar.ultimo; nivel = lambda t: ancla + afirma[AGUA] * (t - hasta)
    while env.ahora < fin and puede(2 * env.costo_minuto):
        env.esperar(2); (a, x), (b, y), (c, z) = env.lecturas[-3:]
        if y - x == z - y: continue
        if not puede(env.costo_calibrar): return {}, b, c
        v0, v1 = nivel(b), env.calibrar(); agua = (v1 - v0) / 2; afirma, desde, hasta, ancla = {AGUA: agua, MEDIDOR: (z - y) / 2 - agua}, b, c, v1
        if puede(env.costos["entrada"] + env.costos["desagüe"]): afirma[OTRO] = agua - env.medir("entrada") + env.medir("desagüe")
    if env.ahora > hasta and puede(env.costo_calibrar):
        if env.calibrar() != nivel(env.ahora): return {}, desde, env.ahora                       # algo cambió sin verse
        hasta = env.ahora
    return afirma, desde, hasta

def etapa02(env):
    """La regla sencilla de la etapa 02, tal cual. Lo que sabe del agua se lee de su registro: su último horizonte observado."""
    sencilla(env); h = dict(env.lecturas); b = env.ahora; a = b - env.H; otro, patron = {}, {}
    for r in env.registro:
        if r["operacion"] == "medir agua": otro[F(r["minuto"])] = F(r["resultado"])
        if r["operacion"] == "calibrar": patron[F(r["minuto"])] = h[F(r["minuto"])] - F(r["resultado"])
    marca = h[b] - h[a]
    if a in patron and b in patron: agua = patron[b] - patron[a]
    elif b in patron and otro.get(a) == h[a]: agua = patron[b] - h[a]
    elif a in otro and b in otro and otro[b] - otro[a] == marca: agua = marca
    else: return {}, a, b
    return {AGUA: agua / env.H, MEDIDOR: (marca - agua) / env.H}, a, b


# ---------- qué conjuntos de operaciones dejan fijada la entrada o salida sin declarar, valga lo que valga cada dato
def conjuntos_que_bastan():
    """Agota: con o sin acción, qué comprar antes, a los 2 minutos y a los 4. Mismo criterio de AFIRMAR del explicador."""
    m = Azar(1000); sub = [c for n in range(5) for c in combinations(OPS, n)]; hallados = set()
    for actua, minutos in product((False, True), (0, 2, 4)):
        for compras in product(sub, *([sub] * (minutos // 2))):
            env = Entorno(m, 99); e = X.Explicador(env); i = ConPatron(e.sistema, env.lecturas); cuenta = Counter()
            def comprar(qs):
                for q in qs: cuenta[q] += 1; i.patron(0) if q == "calibrar" else i.medir(q, 0)
            comprar(compras[0])
            if sum(map(len, compras)) > 5: continue                         # más de cinco compras nunca es lo más barato
            if actua: i.aplicar("B")
            for c in compras[1:]: i.leer(i.ahora + 2, 0); comprar(c)
            duda = X.Explicador.dudosos(i); filas = [x for x, s in i.ecuaciones if not s & duda]
            if determinada(e.cantidades(i)[OTRO], filas): hallados.add((tuple(cuenta[q] for q in OPS), minutos))
    menor = lambda a, b: a != b and a[1] <= b[1] and all(x <= y for x, y in zip(a[0], b[0]))
    return sorted(h for h in hallados if not any(menor(o, h) for o in hallados))


# ---------- un mundo
def hipotesis_cierta(m, b, r):
    """¿Alguna de las hipótesis más simples describe el último minuto? Igual que en romper.py. Devuelve cuántas hay y si está."""
    i, k, u = b.i, len(b.i.tramos) - 1, m.historia[-1]; dentro = lambda v, q: q is not None and (q[0] is None or q[0] <= v) and (q[1] is None or v <= q[1])
    ok = any(dentro(u[OTRO], i._rango({f"{X.ENTRA}·{k}": 1, f"{X.SALE}·{k}": -1}, i.supuestos - e)) and dentro(u[MEDIDOR], i._rango({f"{X.DESVIO}·{k}": 1}, i.supuestos - e))
             and all(dentro(u[q], i._rango({f"{q}·{k}": 1}, i.supuestos - e)) for q in ("entrada", "desagüe")) for e in r["hipotesis"])
    cantidades = [{f"{X.ENTRA}·{k}": 1, f"{X.SALE}·{k}": -1}, {f"{X.DESVIO}·{k}": 1}, {f"entrada·{k}": 1}, {f"desagüe·{k}": 1}]
    hechos = {tuple(i._rango(q, i.supuestos - e) for q in cantidades) for e in r["hipotesis"]}      # sin contar aparte quién lo provocó
    return len(r["hipotesis"]), ok, len(hechos)

def al_final(m, afirma):
    """¿Lo afirmado sigue siendo cierto en el último minuto del horizonte que sigue a la acción?"""
    fin = (m.t1 if m.t1 is not None else m.H) + m.H
    if m.t < fin: m.esperar(fin - m.t)
    return {q: afirma[q] == m.historia[fin - 1][q] for q in afirma}

def una(s):
    if not Azar(s).calibra: return s, None
    out = {}
    def anotar(quien, m, env, afirma, a, b):
        j = juzgar(m, afirma, a, b); out[quien] = {"juicio": j, "afirma": {q: str(v / m.u) for q, v in afirma.items()}, "minutos": float(b - a), "había": b > a and any(h[OTRO] for h in m.historia[int(a):int(b)]), "gasto": float(env.gasto_info), "al final": al_final(m, afirma)}
    m = Azar(s); env = Entorno(m, m.bolsa); b = X.Explicador(env, "pronto"); r = b.investigar(); t = r["tramos"][-1]; k = len(b.i.tramos) - 1
    accion = next((x["operacion"][8:] for x in env.registro if x["operacion"].startswith("aplicar")), None)
    hasta = t["comprobado hasta"] if t["comprobado hasta"] is not None else t["hasta"]
    rango = None if r["cambio oculto"] else b.i._rango(b.cantidades(b.i)[OTRO], b.i.supuestos - b.dudosos(b.i))
    n, ok, hechos = (0, False, 0) if r["cambio oculto"] else hipotesis_cierta(m, b, r)
    extra = {"rango": rango and [None if x is None else str(x / m.u) for x in rango], "en otro tramo": any(OTRO in x["afirma"] for x in r["tramos"][:-1]),
             "nada raro": not r["cambio oculto"] and not b.algo_raro(), "oculto": r["cambio oculto"], "tramos": len(r["tramos"]), "desde": float(t["desde"] - (m.t1 if m.t1 is not None else m.H)) if len(r["tramos"]) > 1 else 0.0, "hipotesis": n, "la cierta está": ok, "hechos": hechos,
             "calibraciones": sum(x["operacion"] == "calibrar" for x in env.registro), "sobra": float(env.presupuesto - env.gasto_info), "accion": accion}
    anotar("explicador", m, env, t["afirma"], t["desde"], hasta); out["explicador"].update(extra)
    casos = {"restar, 2 minutos": lambda e: restar(e, accion, 2), "restar y vigilar": lambda e: vigilar(e, accion), "restar, horizonte": lambda e: restar(e, accion, int(e.H)), "restar, acción propia": lambda e: restar(e, por_la_pendiente(e), 2), "regla de la etapa 02": etapa02}
    for quien, f in casos.items():
        m = Azar(s); env = Entorno(m, m.bolsa)
        try: afirma, a, z = f(env)
        except SinFondos as falta: afirma, a, z = {}, env.ahora, env.ahora
        anotar(quien, m, env, afirma, a, z)
    # sin investigar nada: creer al medidor y suponer que todo está declarado
    m = Azar(s); env = Entorno(m, m.bolsa); t0, h0 = env.ahora, env.habitual
    if accion and env.acciones[accion]["cambia"]: env.aplicar(accion)
    try: env.esperar(2); anotar("creer al medidor", m, env, {AGUA: (env.habitual - h0) / 2, MEDIDOR: F(0), OTRO: F(0)}, t0, env.ahora)
    except SinFondos: pass
    m = Azar(s); p = {**m.precio, "calibrar": 2}
    return s, {"quien": out, "bolsa": m.bolsa, "precio": {q: float(p[q]) for q in OPS}, "minuto": float(m.minuto), "fallas": {q: [None if x is None else float(x) for x in v] for q, v in m.fallas.items()}}


if __name__ == "__main__":
    a, n, destino = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    bastan = conjuntos_que_bastan(); print("Lo mínimo que fija la entrada o salida sin declarar", OPS, "y minutos de espera:", bastan)
    with Pool() as p: todo = {s: r for s, r in p.imap_unordered(una, range(a, a + n), chunksize=4) if r}
    json.dump({str(s): todo[s] for s in sorted(todo)}, open(destino, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nMundos donde se puede calibrar: {len(todo)}\n\n{'':24}{'pregunta':22}{'acierta':>8}{'no afirma':>10}{'FALSO':>6}{'cierto al final':>16}")
    for quien in ("explicador", "restar, 2 minutos", "restar y vigilar", "restar, horizonte", "restar, acción propia", "regla de la etapa 02", "creer al medidor"):
        rs = [r["quien"][quien] for r in todo.values() if quien in r["quien"]]
        for q in PREGUNTAS:
            c = Counter(r["juicio"][q] for r in rs); print(f"{quien:24}{q:22}{c['acierta']:8}{c['no afirma']:10}{c['FALSO']:6}{sum(r['al final'].get(q, False) for r in rs):16}")
        con = [r for r in rs if r["había"]]; print(f"{'':24}había flujo sin declarar en {len(con)}; lo encontró en {sum(r['juicio'][OTRO] == 'acierta' for r in con)}")
        print(f"{'':24}mundos {len(rs)}, gasto medio {sum(r['gasto'] for r in rs) / len(rs):.2f}, minutos comprobados {sum(r['minutos'] for r in rs) / len(rs):.1f}")
    # los silencios
    ex = {s: r["quien"]["explicador"] for s, r in todo.items()}; calla = [s for s in todo if ex[s]["juicio"][OTRO] == "no afirma"]
    costo = lambda r: min(sum(c * r["precio"][q] for c, q in zip(cs, OPS)) + t * r["minuto"] for cs, t in bastan)
    excluye = lambda g: g and (g[0] is not None and F(g[0]) > 0 or g[1] is not None and F(g[1]) < 0)
    clase = {s: "ya se deducía" if excluye(ex[s]["rango"]) or ex[s]["rango"] and ex[s]["rango"][0] is not None and ex[s]["rango"][0] == ex[s]["rango"][1] else "con otra elección" if costo(todo[s]) <= todo[s]["bolsa"] else "no alcanzaba" for s in calla}
    print(f"\nCalla sobre la entrada o salida sin declarar en {len(calla)}:", dict(Counter(clase.values())))
    print("  por bolsa:", {b: dict(Counter(clase[s] for s in calla if todo[s]["bolsa"] == b)) for b in (6, 10, 15, 20)})
    motivo = lambda x: "algo cambió sin verse" if x["oculto"] else "no vio nada raro y no preguntó" if x["nada raro"] else "vio algo raro y no lo resolvió"
    alc = [s for s in calla if clase[s] == "con otra elección"]
    tarde = lambda s: costo(todo[s]) + todo[s]["minuto"] * ex[s]["desde"] <= todo[s]["bolsa"]        # esperando a que empezara el último tramo que juzga el evaluador
    print("  y también alcanzaba para contestarlo en el último tramo:", sum(tarde(s) for s in alc), "| lo había afirmado en un tramo anterior, por motivo:", dict(Counter(motivo(ex[s]) for s in alc if ex[s]["en otro tramo"])))
    print("  con otra elección, «restar, 2 minutos» contestó:", dict(Counter(todo[s]["quien"]["restar, 2 minutos"]["juicio"][OTRO] for s in alc)))
    print("  por qué calló ahí:", dict(Counter(motivo(ex[s]) for s in alc)))
    hay = lambda s: F(todo[s]["quien"]["restar, 2 minutos"]["afirma"].get(OTRO, "0")) != 0
    print("  de esos, había flujo sin declarar:", sum(hay(s) for s in alc), "| cuando no vio nada raro:", [s for s in alc if hay(s) and ex[s]["nada raro"]])
    print("  dinero que sobró, por motivo:", {k: round(sum(v) / len(v), 2) for k in sorted({motivo(ex[s]) for s in alc}) if (v := [ex[s]["sobra"] for s in alc if motivo(ex[s]) == k])})
    print("  en un tramo anterior sí lo afirmó:", sum(ex[s]["en otro tramo"] for s in calla), "y, de los que tenían otra elección,", sum(ex[s]["en otro tramo"] for s in alc))
    print("  con otra elección, «restar y vigilar» contestó:", dict(Counter(todo[s]["quien"]["restar y vigilar"]["juicio"][OTRO] for s in alc)))
    print("  falsos de restar:", [(q, s, todo[s]["fallas"], ex[s]["juicio"][OTRO]) for s in todo for q in ("restar, 2 minutos", "restar y vigilar") if "FALSO" in todo[s]["quien"][q]["juicio"].values()])
    bien = [s for s in todo if ex[s]["juicio"][OTRO] == "acierta"]
    print(f"\nAcierta en {len(bien)}: dice que no hay en {sum(F(ex[s]['afirma'][OTRO]) == 0 for s in bien)} y que sí hay en {sum(F(ex[s]['afirma'][OTRO]) != 0 for s in bien)}")
    print("Bolsas donde alcanzaba:", sum(costo(r) <= r["bolsa"] for r in todo.values()), "de", len(todo))
    print("Hipótesis más simples:", dict(sorted(Counter((min(ex[s]["hipotesis"], 5), ex[s]["la cierta está"]) for s in todo).items())), "(cuántas, ¿está la cierta?; 5 = cinco o más; 0 = cambio oculto)")
    con = [s for s in todo if not ex[s]["nada raro"]]
    print("Mundos donde vio algo raro:", len(con), "| una sola hipótesis y es la cierta:", sum(ex[s]["hipotesis"] == 1 and ex[s]["la cierta está"] for s in con),
          "| un solo relato de los hechos y es el cierto:", sum(ex[s]["hechos"] == 1 and ex[s]["la cierta está"] for s in con), "| la cierta no está:", sum(not ex[s]["la cierta está"] for s in con))
    solo = lambda s: set(todo[s]["fallas"]) <= {"deriva", "fijo", "deriva otro", "fijo otro"}
    print("  de esos relatos únicos y ciertos, solo fallaba un medidor en", sum(ex[s]["hechos"] == 1 and ex[s]["la cierta está"] and solo(s) for s in con))
    v = {s: r["quien"]["restar y vigilar"]["juicio"][OTRO] for s, r in todo.items()}
    print("  un solo relato de los hechos, pero falso:", [s for s in todo if ex[s]["hechos"] == 1 and not ex[s]["la cierta está"]])
    print("  donde vio algo raro, «restar y vigilar» deja medidos agua, medidor, flujos y flujo sin declarar en", sum(v[s] == "acierta" for s in con), "de", len(con))
    print("Entrada o salida sin declarar, explicador contra «restar y vigilar» en el mismo mundo:", dict(Counter((ex[s]["juicio"][OTRO], v[s]) for s in todo)))
    print("Qué hace el agua, lo mismo:", dict(Counter((ex[s]["juicio"][AGUA], todo[s]["quien"]["restar y vigilar"]["juicio"][AGUA]) for s in todo)))
