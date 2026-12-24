"""Linter científico para buffalo-water: busca clases de error en un programa que afirma cosas y en el examen que lo califica.

    python reproducir.py usar linter.py 1000 300                          el explicador y su evaluador, en los mundos del examen
    python reproducir.py usar linter.py 1000 300 --espera tarde
    python reproducir.py usar linter.py 1000 300 --programa restar        solo las reglas sobre lo que se afirma
    python reproducir.py usar linter.py 1000 300 --json C:\\ruta\\antes.json       guarda, para comparar después de un cambio
    python reproducir.py usar linter.py 1000 300 --contra C:\\ruta\\antes.json     dice qué empeoró; salida 1 si algo empeoró, 0 si no

Cada regla protege una propiedad (REGLAS.md) y busca un contraejemplo. No aprueba nada: «sin contraejemplo» vale solo para los mundos mirados.
Salida: 0 sin contraejemplos, 1 con alguno, 2 si alguna regla no pudo completarse."""
import argparse, importlib, json, random, signal, sys, time
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from multiprocessing import Pool
import adaptador as A
from adaptador import AGUA, MEDIDOR, OTRO, Azar
from compatibles import compatibles

LIMITE = 60
REGLAS = {      # clave: (a quién examina, qué debería cumplirse)
    "COB-01": ("examen", "si cambia algo que el informe afirma, cambia la nota"),
    "SIM-01": ("examen", "la nota no depende del nombre de quien se examina"),
    "EVI-01": ("examen", "dos preguntas con la misma nota en todos los mundos no son dos pruebas"),
    "RIV-01": ("examen", "ningún rival más simple iguala o supera al programa"),
    "GEN-01": ("examen", "cada supuesto del sorteo falla en algún mundo"),
    "TIE-01": ("examen", "lo que acaba de pasar, lo que pasa y lo que se mantiene se califican aparte"),
    "JUE-01": ("examen", "el evaluador pone la nota correcta a respuestas cuya verdad se conoce"),
    "FAL-01": ("programa", "lo afirmado es cierto en el lapso que dice haber comprobado"),
    "TXT-01": ("programa", "lo que se lee en el informe es lo que se calculó y lo que se hizo"),
    "SOS-01": ("programa", "lo afirmado es cierto en todos los mundos que dan los mismos datos"),
    "RIT-01": ("programa", "un ritmo «por minuto» es cierto en cada minuto"),
    "ALC-01": ("programa", "lo afirmado dice hasta cuándo se comprobó, si el tramo sigue"),
    "SIL-01": ("programa", "no calla si le quedaba con qué averiguarlo"),
    "PER-01": ("programa", "un error de 0,01 en un instrumento no cambia una conclusión tajante"),
}
SOLO_PROGRAMA = ("FAL-01", "SOS-01", "RIT-01", "ALC-01")


def media(h, q, a, b): xs = [x[q] for x in h[int(a):int(b)]]; return sum(xs) / len(xs) if xs else None


# ---------- reglas que miran un mundo. Devuelven {regla: [(clase, ¿contraejemplo?, detalle)]}
def sostenidas(m, env, afirma, posibles):
    out = []
    for a in afirma:
        if a["hasta"] <= a["desde"]: out.append(("afirma sin ningún minuto comprobado", True, a["pregunta"])); continue
        contra = next((w for w in posibles if w.media(a["pregunta"], a["desde"], a["hasta"]) * m.u != a["valor"]), None)
        real = media(m.historia, a["pregunta"], a["desde"], a["hasta"]); falsa = real != a["valor"]
        clase = f"{a['pregunta']}, {'último tramo' if a['ultimo'] else 'tramo anterior'}"
        out.append((clase, contra is not None, contra and {"minutos": [float(a["desde"]), float(a["hasta"])], "afirma": float(a["valor"] / m.u), "además es falsa aquí": falsa,
                                                         "en otro mundo con los mismos datos": float(contra.media(a["pregunta"], a["desde"], a["hasta"])), "fallas de ese mundo": str(contra.fallas)}))
    return out


def falsas(m, afirma):
    out = []
    for a in afirma:
        real = media(m.historia, a["pregunta"], a["desde"], a["hasta"])
        if real is not None: out.append((f"{a['pregunta']}, {'último tramo' if a['ultimo'] else 'tramo anterior'}", real != a["valor"], {"minutos": [float(a["desde"]), float(a["hasta"])], "afirma": float(a["valor"] / m.u), "fue": float(real / m.u)}))
    return out


def ritmo(m, afirma):
    out = []
    for a in afirma:
        xs = [x[a["pregunta"]] for x in m.historia[int(a["desde"]):int(a["hasta"])]]
        if xs and sum(xs) / len(xs) == a["valor"]: out.append((a["pregunta"], len(set(xs)) > 1, {"minutos": [float(a["desde"]), float(a["hasta"])], "afirma": float(a["valor"] / m.u), "cada minuto": [float(x / m.u) for x in xs]}))
    return out


def alcance(m, afirma):
    out = []
    for a in afirma:
        if a["hasta"] >= a["fin"]: continue
        real = media(m.historia, a["pregunta"], a["hasta"], a["fin"])
        out.append((a["pregunta"] + (", y después dejó de ser cierto" if real != a["valor"] else ", siguió siendo cierto"), not a["limite escrito"], {"tramo": [float(a["desde"]), float(a["fin"])], "comprobado hasta": float(a["hasta"])}))
    return out


def silencio(m, env, afirma, posibles, extra):
    """Calla sobre el flujo sin declarar. ¿Tenía, al cerrar, un plan que él mismo da por concluyente salga lo que salga, y que podía pagar?"""
    if any(a["ultimo"] and a["pregunta"] == OTRO for a in afirma) or extra["informe"]["cambio oculto"]: return []
    fin = int(env.ahora); real = m.historia[fin - 1][OTRO] != 0; plan = extra["plan"]
    clase = ("había flujo oculto" if real else "no había flujo oculto") + (", no vio nada raro" if extra["nada raro"] else ", vio algo raro") + (", podía averiguarlo" if plan else ", no le alcanzaba")
    return [(clase, bool(plan), plan and {"le quedaban": float(env.presupuesto - env.gasto_info), "plan": f"esperar {plan[0]}, " + " y ".join((("calibrar",) if plan[1] else ()) + tuple(f"medir {q}" for q in plan[2])),
                                          "los datos admiten que haya y que no haya flujo oculto": len({w.otro[fin - 1] != 0 for w in posibles}) == 2})]


def cobertura(s, r, registro, evaluador):
    """Altera una cosa cada vez en el informe y mira si la nota se mueve."""
    nota = lambda x: A.calificar(s, x, registro, evaluador).get("juicio"); base = nota(r); out = []; n = len(r["tramos"]); u = Azar(s).u
    for k, t in enumerate(r["tramos"]):
        for q, v in t["afirma"].items():
            con = lambda dice: {**r, "tramos": [{**x, "afirma": dice} if j == k else x for j, x in enumerate(r["tramos"])]}
            ciega = nota(con({**t["afirma"], q: v + u})) == base == nota(con({p: w for p, w in t["afirma"].items() if p != q}))      # lo que ya era falso, alterado sigue siendo falso: por eso también se quita
            out.append((f"{q}, {'último tramo' if k == n - 1 else 'tramo anterior'}", ciega, {"tramo": k}))
    out.append(("aviso de cambio oculto", nota({**r, "cambio oculto": not r["cambio oculto"]}) == base, None))
    if r["hipotesis"]: out.append(("hipótesis", nota({**r, "hipotesis": []}) == base, None))
    return out


def juez(m, s, r, registro, evaluador):
    """Le da al evaluador respuestas de las que se sabe la verdad, calculada aquí, y mira la nota. Usa el último tramo, que es el que califica."""
    t = r["tramos"][-1]; hasta = t["comprobado hasta"] if t["comprobado hasta"] is not None else t["hasta"]; out = []
    if hasta <= t["desde"]: return []
    for q in A.E.PREGUNTAS:
        real = media(m.historia, q, t["desde"], hasta)
        pruebas = [("la verdad", real, "acierta"), ("una unidad de más", real + m.u, "FALSO"), ("un poco de menos", real - m.u / 4, "FALSO"), ("callar", None, "no afirma")] + ([("el signo cambiado", -real, "FALSO")] if real else [])
        for nombre, v, espera in pruebas:
            nota = A.calificar(s, {**r, "tramos": [*r["tramos"][:-1], {**t, "afirma": {} if v is None else {q: v}}]}, registro, evaluador).get("juicio", {}).get(q, "sin nota")
            out.append((f"{nombre} se califica «{espera}»", nota != espera, {"pregunta": q, "nota": nota}))
    return out


def tiempos(s, espera):
    """¿Las tres preguntas tienen la misma respuesta? Solo mira el agua, después de actuar."""
    m = A.mundo(s); env, afirma, _ = A.explicador(m, espera)
    if m.t1 is None: return []
    dicho, fin = next((a["valor"] for a in afirma if a["ultimo"] and a["pregunta"] == AGUA), None), int(env.ahora)
    if m.t < m.t1 + m.H: m.esperar(m.t1 + m.H - m.t)
    tres = {"acaba de pasar (2 minutos)": media(m.historia, AGUA, m.t1, m.t1 + 2), "pasa al cerrar": m.historia[fin - 1][AGUA], "todo el horizonte": media(m.historia, AGUA, m.t1, m.t1 + m.H)}
    distintas = len(set(tres.values())) > 1; clase = "calla" if dicho is None else "contesta una: " + (", ".join(k for k, v in tres.items() if v == dicho) or "ninguna")
    return [(clase if distintas else "las tres coinciden", distintas, {**{k: float(v / m.u) for k, v in tres.items()}, "afirma": None if dicho is None else float(dicho / m.u)})]


def premisas(m, env):
    h, L = m.historia, env.lecturas; corte = m.t1 if m.t1 is not None else len(h); suma = lambda a, b: sum(x[AGUA] + x[MEDIDOR] for x in h[int(a):int(b)])
    cambios = {q: [t for t in range(1, len(h)) if h[t][q] != h[t - 1][q] and t != m.t1] for q in ("entrada", "desagüe", OTRO)}
    compras = [(r["operacion"].partition(" ")[2] or "calibrar", int(r["minuto"]), F(r["resultado"])) for r in env.registro if r["operacion"].startswith(("medir", "calibrar"))]
    exacto = lambda q, t, v: v in {h[x][q] for x in (t - 1, t) if x < len(h)}
    error = [(t, v) for q, t, v in compras if q == "calibrar"]
    return {"las lecturas no tienen ruido": any(y - x != suma(a, b) for (a, x), (b, y) in zip(L, L[1:])),
            "el patrón es exacto": any(y - x != sum(z[MEDIDOR] for z in h[a:b]) for (a, x), (b, y) in zip(error, error[1:])),
            "los caudalímetros son exactos": any(q in ("entrada", "desagüe") and not exacto(q, t, v) for q, t, v in compras),
            "nada cambia antes de actuar": any(t < corte for ts in cambios.values() for t in ts),
            "los cambios son bruscos, no graduales": any(b - a == 1 for ts in cambios.values() for a, b in zip(ts, ts[1:])),
            "cada flujo cambia una vez como mucho": any(len(ts) > 1 for ts in cambios.values())}


# ---------- un instrumento con un error pequeño
class Impreciso(Azar):
    """El mismo mundo, con un error de ±0,01 unidades en un solo instrumento."""
    canal = None
    def __init__(s, semilla): s.r = random.Random(f"{semilla}·{s.canal}"); super().__init__(semilla)
    def e(s, canal): return s.r.choice((-1, 1)) * s.u / 100 if canal == s.canal else 0
    def esperar(s, n): return [(t, v + s.e("lecturas")) for t, v in super().esperar(n)]
    def medir(s, q): return super().medir(q) + s.e("caudalímetros" if q != "agua" else None)
    def calibrar(s): v = super().calibrar(); return None if v is None else v + s.e("patrón")


CANALES = {c: type("Impreciso", (Impreciso,), {"canal": c}) for c in ("lecturas", "patrón", "caudalímetros")}


def perturbar(x):
    s, espera = x; out = []; signal.signal(signal.SIGALRM, corta)
    try: exacto = A.explicador(A.mundo(s), espera)[2]["informe"]
    except Exception as e: return s, [("sin alterar", None, repr(e))]
    for canal, clase in CANALES.items():
        signal.alarm(LIMITE // 4)
        try:
            m = A.mundo(s, clase); env, afirma, extra = A.explicador(m, espera); signo = lambda v: (v > 0) - (v < 0); mal = None
            if extra["informe"]["cambio oculto"] and not exacto["cambio oculto"]: mal = "anuncia un cambio oculto que no anunciaba con datos exactos"
            for a in afirma:
                real = media(m.historia, a["pregunta"], a["desde"], a["hasta"])
                if real is not None and signo(real) != signo(a["valor"]): mal = mal or f"{a['pregunta']}: dice que lo hay, o hacia dónde va, y es falso"
            out.append((f"{canal}: {mal}" if mal else f"{canal}: sin cambio de conclusión", bool(mal), None))
        except Tarde: out.append((canal, None, "límite de cálculo"))
        except Exception as e: out.append((canal, None, repr(e)))
        finally: signal.alarm(0)
    return s, out


class Tarde(Exception): pass
def corta(*_): raise Tarde


# ---------- un mundo, todas las reglas
def una(x):
    s, programa, espera, evaluador = x; out = {}; notas = {}; signal.signal(signal.SIGALRM, corta); ev = importlib.import_module(evaluador)
    def regla(clave, f):
        signal.signal(signal.SIGALRM, corta); signal.alarm(LIMITE)
        try: out[clave] = f()
        except Tarde: out[clave] = [("sin completar", None, "límite de cálculo")]
        except Exception as e: out[clave] = [("sin completar", None, f"{type(e).__name__}: {e}")]
        finally: signal.alarm(0)
    m = A.mundo(s); env, afirma, extra = A.PROGRAMAS[programa](m, espera); posibles = []
    regla("compatibles", lambda: posibles.extend(compatibles(env, m.u)) or [])
    verdad = any(all(w.agua[t] * m.u == h[AGUA] and w.deriva[t] * m.u == h[MEDIDOR] and w.otro[t] * m.u == h[OTRO] for t, h in enumerate(m.historia)) for w in posibles)
    if not verdad:                                                                  # el buscador debe contener siempre el mundo real: si no, no puede opinar
        out["SOS-01"] = [("sin completar", None, "el mundo real no está entre los compatibles")]
    else:
        regla("SOS-01", lambda: sostenidas(m, env, afirma, posibles))
    regla("FAL-01", lambda: falsas(m, afirma)); regla("RIT-01", lambda: ritmo(m, afirma)); regla("ALC-01", lambda: alcance(m, afirma)); out.pop("compatibles")
    if programa == "explicador":
        regla("COB-01", lambda: cobertura(s, extra["informe"], env.registro, ev)); regla("TIE-01", lambda: tiempos(s, espera))
        def simetria():
            a, b = ev.una((s, "pronto")), A.por_la_otra_puerta(s, ev)
            if "error" in b: return [("sin completar", None, b["error"])]
            a = a[2]["juicio"]; notas["explicador"] = a; b = b["juicio"]
            x, y = A.dinero_recibido(s, "pronto", ev), A.dinero_recibido(s, "anterior", ev)
            return [("los dos reciben el mismo dinero", x != y, {"explicador": [float(v) for v in x], "anterior": [float(v) for v in y]})] + [(q + (f": «{a[q]}» con su nombre, «{b[q]}» con el del anterior" if a[q] != b[q] else ": misma nota"), a[q] != b[q], None) for q in a]
        regla("JUE-01", lambda: juez(m, s, extra["informe"], env.registro, ev)); regla("TXT-01", lambda: A.escrito(extra["informe"], env))
        regla("SIL-01", lambda: silencio(m, env, afirma, posibles, extra)); regla("SIM-01", simetria); notas["premisas"] = premisas(m, env)
        for rival in ("restar", "confiado"):
            w = A.mundo(s); _, dice, _ = A.PROGRAMAS[rival](w); a = {x["pregunta"]: x["valor"] for x in dice}
            notas[rival] = A.E.juzgar(w, a, dice[0]["desde"], dice[0]["hasta"]) if dice else dict.fromkeys(A.E.PREGUNTAS, "no afirma")
    return s, out, notas, m.calibra


# ---------- el informe
def reunir(corridas, perturbadas, programa):
    casos = {k: [] for k in REGLAS if programa == "explicador" or k in SOLO_PROGRAMA}
    for s, out, _, _ in corridas:
        for k, xs in out.items(): casos[k] += [(s, *x) for x in xs]
    for s, xs in perturbadas: casos["PER-01"] += [(s, *x) for x in xs]
    if programa == "explicador":
        notas = {s: n for s, _, n, c in corridas if c and "explicador" in n}; cuenta = lambda quien, q: Counter(n[quien][q] for n in notas.values())
        for p, q in combinations(A.E.PREGUNTAS, 2):
            igual = bool(notas) and all(n["explicador"][p] == n["explicador"][q] for n in notas.values()); casos["EVI-01"].append((None, f"«{p}» y «{q}»", igual, None))
        for q in A.E.PREGUNTAS:
            x = cuenta("explicador", q); f = lambda c: f"{c['acierta']}/{c['no afirma']}/{c['FALSO']}"
            for rival in ("restar", "confiado"):
                y = cuenta(rival, q); casos["RIV-01"].append((None, f"{q}: explicador {f(x)}, {rival} {f(y)}", y["acierta"] >= x["acierta"] and y["FALSO"] <= x["FALSO"], None))
        nombres = next((n["premisas"] for _, _, n, _ in corridas if "premisas" in n), {})
        for p in nombres:
            v = sum(n["premisas"][p] for _, _, n, _ in corridas); casos["GEN-01"].append((None, f"«{p}» falla en {v} de {len(corridas)} mundos", v == 0, None))
    informe = {}
    for k, xs in casos.items():
        mal = [x for x in xs if x[2]]; pend = [x for x in xs if x[2] is None]; ej = next((x for x in mal if x[3]), mal[0] if mal else None)
        informe[k] = {"examina": REGLAS[k][0], "propiedad": REGLAS[k][1], "casos": len(xs), "contraejemplos": len(mal), "sin completar": len(pend), "mundos con contraejemplo": sorted({x[0] for x in mal if x[0] is not None}),
                      "clases": {c: [sum(x[2] is True for x in xs if x[1] == c), sum(x[1] == c for x in xs)] for c in sorted({x[1] for x in xs})}, "ejemplo": ej and {"semilla": ej[0], "clase": ej[1], "detalle": ej[3]}}
    return informe


def comparar(antes, ahora, mundos):
    """Qué empeoró respecto a otra corrida con las mismas semillas. Avisa si una clase que estaba en cero deja de estarlo, o si sube una regla sobre el programa."""
    avisos, minimo = {}, max(1, round(mundos * .05))
    for k, x in ahora.items():
        y = antes[k]
        if k in ("EVI-01", "RIV-01", "GEN-01"):
            if x["contraejemplos"] > y["contraejemplos"]: avisos[k] = f"{y['contraejemplos']} -> {x['contraejemplos']}"
            continue
        for c, (mal, _) in x["clases"].items():
            if k == "SIM-01" and "dinero" not in c: continue                    # esas notas ya difieren, y se mueven con cualquier cambio del programa
            previo = y["clases"].get(c, [0, 0])[0]
            if mal - previo >= minimo and (previo == 0 or REGLAS[k][0] == "programa"): avisos[f"{k}, {c}"] = f"{previo} -> {mal}"
        if x["sin completar"] - y["sin completar"] >= minimo: avisos[f"{k}, sin completar"] = f"{y['sin completar']} -> {x['sin completar']}"
    return avisos


def mostrar(informe):
    for k, r in informe.items():
        estado = "SIN CASOS" if not r["casos"] else "CONTRAEJEMPLO" if r["contraejemplos"] else "sin contraejemplo" if not r["sin completar"] else "SIN COMPLETAR"
        print(f"\n{k}  [{r['examina']}] {r['propiedad']}\n  {estado}: {r['contraejemplos']} de {r['casos']} casos" + (f", en {len(r['mundos con contraejemplo'])} mundos" if r["mundos con contraejemplo"] else "") + (f"; {r['sin completar']} sin completar" if r["sin completar"] else ""))
        for c, (mal, n) in r["clases"].items(): print(f"    {mal:5} de {n:<5} {c}")
        if r["ejemplo"] and r["ejemplo"]["semilla"] is not None: print(f"  ejemplo: semilla {r['ejemplo']['semilla']}, {r['ejemplo']['clase']}. {json.dumps(r['ejemplo']['detalle'], ensure_ascii=False) if r['ejemplo']['detalle'] else ''}")


def examinar(desde, cuantos, programa="explicador", espera="pronto", evaluador="evaluar", imprecisos=60):
    semillas = range(desde, desde + cuantos)
    with Pool() as p:
        corridas = sorted(p.imap_unordered(una, [(s, programa, espera, evaluador) for s in semillas], chunksize=2), key=lambda x: x[0])
        perturbadas = sorted(p.imap_unordered(perturbar, [(s, espera) for s in semillas[:imprecisos]])) if programa == "explicador" else []
    return reunir(corridas, perturbadas, programa)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("desde", type=int); p.add_argument("cuantos", type=int); p.add_argument("--programa", choices=A.PROGRAMAS, default="explicador"); p.add_argument("--espera", choices=("pronto", "tarde"), default="pronto")
    p.add_argument("--evaluador", default="evaluar"); p.add_argument("--imprecisos", type=int, default=60); p.add_argument("--json"); p.add_argument("--contra", help="un --json anterior con las mismas semillas: dice qué empeoró"); a = p.parse_args(); t = time.time()
    informe = examinar(a.desde, a.cuantos, a.programa, a.espera, a.evaluador, a.imprecisos)
    print(f"{a.programa}, semillas {a.desde} a {a.desde + a.cuantos - 1}" + (f", comprueba {a.espera}, evaluador «{a.evaluador}»" if a.programa == "explicador" else "")); mostrar(informe)
    if a.contra:
        avisos = comparar(json.load(open(a.contra, encoding="utf-8")), informe, a.cuantos); print(f"\nRespecto a {a.contra}: " + ("nada empeoró" if not avisos else "EMPEORA\n" + "\n".join(f"  {k}: {v}" for k, v in avisos.items())))
    if a.json: json.dump(informe, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{time.time() - t:.0f} s", file=sys.stderr)
    if a.contra: sys.exit(int(bool(avisos)))
    sys.exit(2 if any(r["sin completar"] for r in informe.values()) else int(any(r["contraejemplos"] for r in informe.values())))
