"""Aplica las reglas del linter al explicador de la etapa 08, junto al de la 05 y a la resta, en los mismos mundos.

    python reproducir.py usar revisar_08.py 400000 1000 [salida.json]          necesita las etapas 06 y 08 en el repositorio

Es solo un adaptador: las reglas (`linter.py`, `compatibles.py`) son las del commit 47bd7e9, sin cambios. La 08 tiene dos clases de frase:
  MEDIDO  un promedio entre dos calibraciones. Se le exige ser cierto como promedio, y en todos los mundos que dan los mismos datos.
  SI…     una condicional. Se le exige lo mismo, pero solo en los mundos donde la condición se cumple. También se cuenta sin condición."""
import json, sys
from collections import Counter
from multiprocessing import Pool
import adaptador as A, linter as L
from adaptador import AGUA, MEDIDOR, OTRO, Azar, Entorno
from compatibles import compatibles
import evaluar_b as EB
import explicador_b as B


def afirmaciones(r):
    out = []
    for k, l in enumerate(r["lapsos"]):
        for clase, d in (("mide", l["mide"]), ("si", l["si"])):
            for q, v in d.items(): out.append({"tramo": k, "ultimo": k == len(r["lapsos"]) - 1, "pregunta": q, "valor": v, "desde": l["desde"], "hasta": l["hasta"], "fin": l["hasta"], "limite escrito": True, "clase": clase})
    return out


def segunda(m):
    env = Entorno(m, m.bolsa); e = B.ExplicadorB(env); r = e.investigar(); return env, afirmaciones(r), r, e


def constante(xs): return len(set(xs)) <= 1


def sin_apoyo(m, a, posibles, condicion):
    """¿Hay un mundo con los mismos datos donde la frase es falsa? Con condición, solo cuentan los mundos donde nada cambió en el lapso."""
    x, y = int(a["desde"]), int(a["hasta"])
    return next((w for w in posibles if w.media(a["pregunta"], x, y) * m.u != a["valor"] and (not condicion or constante(w.agua[x:y]) and constante(w.otro[x:y]))), None)


def resumen(m, env, afirma):
    """Cuánto dice, con la misma vara para todos: ¿contestó sobre el flujo oculto?, ¿lo encontró?, ¿cuántos minutos cubre después de actuar?"""
    h = m.historia; fin = int(env.ahora); inicio = m.t1 if m.t1 is not None else m.H; flujo = [a for a in afirma if a["pregunta"] == OTRO]
    cubre = lambda xs: len({t for a in xs for t in range(int(a["desde"]), int(a["hasta"])) if t >= inicio})
    bien = lambda a: all(x[OTRO] == a["valor"] for x in h[int(a["desde"]):int(a["hasta"])])
    ritmo = next((a for a in reversed(afirma) if a["pregunta"] == AGUA), None)
    return {"contesta flujo": bool(flujo), "encuentra": any(a["valor"] != 0 and bien(a) for a in flujo), "había": any(x[OTRO] for x in h), "falsa en promedio": any(L.media(h, a["pregunta"], a["desde"], a["hasta"]) != a["valor"] for a in afirma if a["hasta"] > a["desde"]),
            "falsa por minuto": any(x[a["pregunta"]] != a["valor"] for a in afirma for x in h[int(a["desde"]):int(a["hasta"])]), "minutos agua": cubre([a for a in afirma if a["pregunta"] == AGUA]), "minutos flujo": cubre(flujo), "minutos": fin - inicio,
            "gasto": float(env.gasto_info), "sobra": float(env.presupuesto - env.gasto_info), "lo último es lo de ahora": bool(ritmo and h[-1][AGUA] == ritmo["valor"]), "habla del agua": bool(ritmo)}


def una(s):
    m = A.mundo(s)
    if not m.calibra: return s, None
    out = {}
    for quien in ("explicador", "vigilar", "restar"):
        w = A.mundo(s); env, af, _ = A.PROGRAMAS[quien](w); out[quien] = resumen(w, env, af)
    env, af, r, e = segunda(m); out["segunda"] = resumen(m, env, af); ps = compatibles(env, m.u); h = m.historia; fr = []
    real = any(all(w.agua[t] * m.u == x[AGUA] and w.otro[t] * m.u == x[OTRO] and w.deriva[t] * m.u == x[MEDIDOR] for t, x in enumerate(h)) for w in ps)
    for a in af:
        si = a["clase"] == "si"; x, y = int(a["desde"]), int(a["hasta"]); cumple = constante([(z["entrada"], z["desagüe"], z[OTRO]) for z in h[x:y]]); w = sin_apoyo(m, a, ps, si)
        fr.append({"clase": a["clase"], "falsa": L.media(h, a["pregunta"], x, y) != a["valor"], "cumple": cumple, "sin apoyo": w is not None, "ejemplo": w and [x, y, float(a["valor"] / m.u), str(w.fallas)], "sin apoyo si se olvida el SI": si and sin_apoyo(m, a, ps, False) is not None})
    for a, b in r["ocultos"]: fr.append({"clase": "oculto", "falsa": constante([(z["entrada"], z["desagüe"], z[OTRO]) for z in h[int(a):int(b)]]), "sin apoyo": any(constante(w.agua[int(a):int(b)]) and constante(w.otro[int(a):int(b)]) for w in ps)})
    # el silencio: ¿podía pagar los dos flujos ahora y tenía ya un lapso reciente donde usarlos?
    plan = None
    if not out["segunda"]["contesta flujo"]:
        queda, c, q = env.presupuesto - env.gasto_info, env.costo_calibrar + 2 * env.costo_minuto, env.costos["entrada"] + env.costos["desagüe"]
        plan = "le alcanzaba otra calibración y los flujos" if queda >= 2 * env.costo_calibrar + 2 * env.costo_minuto + q else "no le alcanzaba al cerrar"
    # lo que supone: ¿alguna hipótesis de la lista describe lo que hay al final?
    raro = [s for s in r["hipotesis"]] != [frozenset()]; i, k = e.i, len(e.i.tramos) - 1; u = h[-1]; dentro = lambda v, q: q is not None and (q[0] is None or q[0] <= v) and (q[1] is None or v <= q[1])
    ok = lambda x: dentro(u[OTRO], i._rango({f"{A.X.ENTRA}·{k}": 1, f"{A.X.SALE}·{k}": -1}, i.supuestos - x)) and dentro(u[MEDIDOR], i._rango({f"{A.X.DESVIO}·{k}": 1}, i.supuestos - x)) and all(dentro(u[q], i._rango({f"{q}·{k}": 1}, i.supuestos - x)) for q in ("entrada", "desagüe"))
    vale = [ok(x) for x in r["hipotesis"]]
    out["segunda"] |= {"frases": fr, "mundo real entre los compatibles": real, "silencio": plan, "hipotesis": len(vale), "la cierta está": any(vale), "nada raro": not raro, "se contradice": r["cambio oculto"], "ocultos": len(r["ocultos"])}
    return s, out


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    desde, n = int(sys.argv[1]), int(sys.argv[2])
    with Pool() as p: R = {s: r for s, r in p.imap_unordered(una, range(desde, desde + n), chunksize=4) if r}
    N = len(R); print(f"Semillas {desde} a {desde + n - 1}, {N} mundos con patrón\n")
    print(f"{'':12}{'falsa(minuto)':>14}{'falsa(prom.)':>13}{'contesta flujo':>15}{'lo encuentra':>13}{'min. agua':>10}{'min. flujo':>11}{'ritmo de ahora':>15}{'gasto':>7}{'sobra':>7}")
    for q in ("explicador", "segunda", "vigilar", "restar"):
        x = [r[q] for r in R.values()]; t = sum(y["minutos"] for y in x) or 1; su = lambda k: sum(y[k] for y in x)
        print(f"{q:12}{su('falsa por minuto'):14}{su('falsa en promedio'):13}{su('contesta flujo'):15}{su('encuentra'):13}{su('minutos agua') / t:10.0%}{su('minutos flujo') / t:11.0%}{su('lo último es lo de ahora'):15}{su('gasto') / N:7.2f}{su('sobra') / N:7.2f}")
    print("había flujo oculto en", sum(r["segunda"]["había"] for r in R.values()))
    S = {s: r["segunda"] for s, r in R.items()}; print("\nEl mundo real falta entre los compatibles en", sum(not x["mundo real entre los compatibles"] for x in S.values()))
    for c in ("mide", "si", "oculto"):
        f = [(s, y) for s, x in S.items() for y in x["frases"] if y["clase"] == c]; mal = [(s, y) for s, y in f if y["sin apoyo"]]
        print(f"{c}: {len(f)} frases, falsas {sum(y['falsa'] for _, y in f)}, sin apoyo {len(mal)}" + (f", falsas con la condición cumplida {[s for s, y in f if y['falsa'] and y['cumple']]}, sin apoyo si se olvida el SI {sum(y['sin apoyo si se olvida el SI'] for _, y in f)}" if c == "si" else "") + (f"\n   ejemplos: {[(s, y.get('ejemplo')) for s, y in mal[:3]]}" if mal else ""))
    print("\nSilencios sobre el flujo:", dict(Counter((x["silencio"], "había" if x["había"] else "no había") for x in S.values() if x["silencio"])))
    print("Hipótesis:", dict(Counter(("se contradice, no da ninguna" if x["se contradice"] else "nada raro" if x["nada raro"] else "una" if x["hipotesis"] == 1 else "varias", "está la cierta" if x["la cierta está"] else "no está la cierta") for x in S.values())))
    if len(sys.argv) > 3: json.dump(R, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, default=str)
