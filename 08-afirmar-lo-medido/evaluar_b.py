"""Juzga TODAS las frases de las dos versiones, minuto a minuto, y no solo el último tramo.   python evaluar_b.py desde cuantos salida.json"""
import json, sys
from collections import Counter
from multiprocessing import Pool
from evaluar import juzgar, media                            # pone las rutas
from entorno import Entorno
from explicador import Explicador
from explicador_b import AGUA, ExplicadorB, MEDIDOR, OTRO
from mundos_azar import Azar

def cada_minuto(m, a, b, q, v): return all(m.historia[t][q] == v for t in range(int(a), int(b)))

def una(s):
    if not Azar(s).calibra: return s, None
    m = Azar(s); env = Entorno(m, m.bolsa); r = Explicador(env).investigar(); mal = []
    for t in r["tramos"]:                                      # la primera versión habla de ritmos: «el agua baja 3 por minuto»
        hasta = t["comprobado hasta"] or t["hasta"]; mal += [q for q, v in t["afirma"].items() if not cada_minuto(m, t["desde"], hasta, q, v)]
    t = r["tramos"][-1]; a = {"frases falsas": mal, "gasto": float(env.gasto_info), "último": juzgar(m, t["afirma"], t["desde"], t["comprobado hasta"] or t["hasta"])}
    m = Azar(s); env = Entorno(m, m.bolsa); r = ExplicadorB(env).investigar(); L = r["lapsos"]; mal, si = [], Counter()
    for l in L:
        mal += [q for q, v in l["mide"].items() if media(m.historia, l["desde"], l["hasta"], q) != v]
        for v in l["si"].values():
            tramo = m.historia[int(l["desde"]):int(l["hasta"])]; cumple = len({(h["entrada"], h["desagüe"], h[OTRO]) for h in tramo}) == 1
            si["cierta" if cada_minuto(m, l["desde"], l["hasta"], OTRO, v) else "falsa y la condición se cumplía" if cumple else "la condición no se cumplía"] += 1
    mal += ["oculto" for x, y in r["ocultos"] if cada_minuto(m, x, y, AGUA, m.historia[int(x)][AGUA])]
    u = L[-1] if L else None; ahora = m.historia[-1]
    b = {"frases falsas": mal, "si": dict(si), "gasto": float(env.gasto_info), "lapsos": len(L), "ocultos": len(r["ocultos"]),
         "último": juzgar(m, {**u["mide"], **u["si"]}, u["desde"], u["hasta"]) if u else None, "ritmo de ahora": bool(u and u["mide"][AGUA] == ahora[AGUA]),
         "encontró": any(v != 0 and cada_minuto(m, l["desde"], l["hasta"], OTRO, v) for l in L for v in l["si"].values())}
    a["encontró"] = any(t["afirma"].get(OTRO, 0) != 0 and cada_minuto(m, t["desde"], t["comprobado hasta"] or t["hasta"], OTRO, t["afirma"][OTRO]) for t in Explicador_tramos(s))
    return s, {"primera": a, "segunda": b, "había": any(h[OTRO] for h in m.historia), "fallas": {k: [None if x is None else float(x) for x in v] for k, v in m.fallas.items()}}

def Explicador_tramos(s): m = Azar(s); return Explicador(Entorno(m, m.bolsa)).investigar()["tramos"]

if __name__ == "__main__":
    a, n, destino = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    with Pool() as p: todo = {s: r for s, r in p.imap_unordered(una, range(a, a + n), chunksize=8) if r}
    todo = {s: todo[s] for s in sorted(todo)}; json.dump(todo, open(destino, "w", encoding="utf-8"), ensure_ascii=False, indent=1); N = len(todo)
    print(f"Mundos donde se puede calibrar: {N}")
    for q in ("primera", "segunda"):
        rs = [r[q] for r in todo.values()]; c = Counter((r["último"] or {}).get(OTRO, "no afirma") for r in rs); w = Counter((r["último"] or {}).get(AGUA, "no afirma") for r in rs)
        print(f"{q:8} mundos con alguna frase falsa: {sum(bool(r['frases falsas']) for r in rs)}   gasto medio {sum(r['gasto'] for r in rs) / N:.2f}\n{'':9}en lo último que dice (evaluador de la etapa 05): agua {dict(sorted(w.items()))}, sin declarar {dict(sorted(c.items()))}")
        print(f"{'':9}encontró una entrada o salida sin declarar en {sum(r['encontró'] for r in rs)} de {sum(r['había'] for r in todo.values())} donde la había")
    si = Counter()
    for r in todo.values(): si.update(r["segunda"]["si"])
    print("segunda: frases con «SI…»:", dict(sorted(si.items()))); print("semillas falsas:", {q: [s for s, r in todo.items() if r[q]["frases falsas"]][:12] for q in ("primera", "segunda")})
