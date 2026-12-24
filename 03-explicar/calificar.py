"""Compara lo que dijo Buffalo (explicaciones.json) con la realidad de cada mundo, y pregunta si OTRAS mediciones, pagables con el
mismo dinero y razonadas por el mismo núcleo, habrían dejado menos explicaciones. Esto último lo decido yo, no Buffalo."""
import json, sys, time
from fractions import Fraction as F
from itertools import combinations
from multiprocessing import Pool
sys.path.insert(0, "Buffalo-E1-v0.2.1")
from correr import cargar
from entorno import Entorno, SinFondos
from explicar import Explicador, lo_que_dice
from prototipos.nivel0.nucleo import DESVIO, ENTRA, SALE

def f(x): return None if x is None else F(str(x))
def dentro(v, r): return (r[0] is None or f(r[0]) <= v) and (r[1] is None or v <= f(r[1]))

def verdad(m, acciones):
    """Lo que de verdad hubo en cada tramo, en las unidades del caso. None donde no fue constante."""
    w = cargar("mundos_e1.py")[m](); u = w._u; out = {SALE: [F(0)], ENTRA: [F(0)], DESVIO: [w._r*u if w._z else F(0)], "entrada": [w._a*u], "desagüe": [w._d*u]}
    for a in acciones:
        w.aplicar(a); out[SALE].append(w._l*u); out[ENTRA].append(F(0)); out[DESVIO].append(w._r*u); out["entrada"].append(w._a*u); out["desagüe"].append(w._d*u)
    return out, w

def coincide(h, v, malas_reales):
    """¿Esta historia dice exactamente lo que pasó? (flujos, fuga, medidor y qué medición estaba mal; quién lo provocó no se exige)"""
    malas = {s for s in h["retira"] if s.startswith("la medición")}
    return not any("constantes" in s for s in h["retira"]) and dentro(F(0), h["error fijo"]) and malas == malas_reales and all(dentro(x, r) for q in v for x, r in zip(v[q], h[q]))

def malas_de(reg, m):
    w = cargar("mundos_e1.py")[m](); return w._s != 0

def analizar(m, r):
    b = r["buffalo"]; acc = [x["operacion"][8:] for x in r["registro"] if x["operacion"].startswith("aplicar")]; v, w = verdad(m, acc)
    n, malas, vistas = 0, set(), 0
    for x in r["registro"]:                                       # numerar como el núcleo las mediciones que recibió
        if x["operacion"].startswith("medir"):
            n += 1
            if x["operacion"] == "medir agua" and w._s and acc: malas.add(f"la medición {n} («agua») es exacta")
    hs = b["explicaciones"]; ok = [h["en_palabras"] for h in hs if coincide(h, v, malas)]
    fuga = {("sí" if not dentro(F(0), h[SALE][-1]) else "no") for h in hs}; der = {("sí" if not all(dentro(F(0), x) for x in h[DESVIO]) else "no") for h in hs}
    fis = {}                                                      # historias que difieren en los hechos, no en quién los provocó
    for h in hs: fis.setdefault(json.dumps([h[q] for q in v] + [h["error fijo"], sorted(s for s in h["retira"] if s.startswith("la medición"))]), h)
    real_fuga = "sí" if w._l and acc else "no"; real_der = "sí" if w._r and (acc or w._z) else "no"
    return {"explicaciones": len(hs), "hechos distintos": len(fis), "incluye la verdad": len(ok), "fuga": sorted(fuga), "fuga real": real_fuga, "habitual deriva": sorted(der), "deriva real": real_der,
            "verdad con una falla más": None, "agua ahora": b["agua ahora"], "balance": b["balance ahora"], "balance real": str(w.real()["balance"]) if not w._t else "-", "efectos": b.get("efectos"), "cierre": b["cierre"]["razones"], "pendiente": b["cierre"]["pendiente"],
            "con una más": b["cuántas con una falla más"], "sobra": float(w._b) - r["gasto_informacion"]}

def plan(t):
    m, antes, despues, accion = t
    w = cargar("mundos_e1.py")[m](); env = Entorno(w, w.presentacion()["presupuesto"]); b = Explicador(env, False)
    def comprar(qs):
        for q in qs:
            if q == "calibrar": b.i.patron(env.calibrar())
            else: b.i.medir(q, env.medir(q))
    try:
        comprar(antes); env.aplicar(accion); b.i.aplicar(accion); b.esperar(env.H, ""); comprar(despues)
    except SinFondos: return None
    r = {"registro": env.registro, "buffalo": lo_que_dice(b), "gasto_informacion": float(env.gasto_info)}
    a = analizar(m, r); return m, antes, despues, a["explicaciones"], a["hechos distintos"], a["incluye la verdad"], float(env.gasto_info), [h["en_palabras"] for h in r["buffalo"]["explicaciones"]], r["buffalo"]["cierre"]["razones"]

if __name__ == "__main__":
    d = json.load(open("explicaciones.json")); out = {}
    for modo, ms in d.items():
        for m in sorted(ms):
            if ms[m]["buffalo"]: out.setdefault(modo, {})[m] = a = analizar(m, ms[m]); print(modo, m, json.dumps(a, ensure_ascii=False))
    ops = ["calibrar", "agua", "entrada", "desagüe"]; sub = [c for n in range(5) for c in combinations(ops, n)]; tareas = []
    for m in ("W02", "W03", "W04", "W05", "W06", "W08"):
        w = cargar("mundos_e1.py")[m](); p = w.presentacion(); c = {**p["costos"], "calibrar": p["costo_calibrar"]}
        for a in sub:
            for z in sub:
                if any(c[q] is None for q in a + z): continue
                g = F(p["presupuesto"]) - sum(F(c[q]) for q in a + z) - F(p["costo_por_minuto"]) * w._h
                if g >= 0 and g < min(x for x in c.values() if x) : tareas.append((m, a, z, "B"))   # planes que gastan casi todo
    print(len(tareas), "planes"); t0 = time.time(); mejores = {}
    with Pool(2) as pool:
        for r in pool.imap_unordered(plan, tareas):
            if r: mejores.setdefault(r[0], []).append(r)
    for m, rs in sorted(mejores.items()):
        rs.sort(key=lambda r: (-bool(r[5]), r[3], r[6])); print("\n", m, "planes", len(rs), "con la verdad en pie", sum(bool(r[5]) for r in rs))
        for r in rs[:2]: print("   mejor:", "antes", r[1], "después", r[2], "| explicaciones", r[3], "hechos", r[4], "verdad", r[5], "gasto", r[6], r[7][:6], r[8])
    json.dump(out, open("calificacion.json", "w"), ensure_ascii=False, indent=1); print(round(time.time() - t0), "s")
