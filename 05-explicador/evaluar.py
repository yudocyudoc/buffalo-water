"""Compara lo que AFIRMA cada investigador con lo que de verdad pasó, en mundos sorteados.   python evaluar.py desde cuantos salida.json"""
import json, signal, sys, time
from collections import Counter
from multiprocessing import Pool
import explicador as X
from entorno import Entorno
from mundos_azar import Azar
import explicar as V                                         # el Buffalo anterior con propósito de explicar
PREGUNTAS = ("cambio del agua", "deriva del medidor", "flujo sin declarar")
LIMITE = 60

def media(h, a, b, q):
    xs = [h[t][q] for t in range(int(a), int(b))]; return sum(xs) / len(xs) if xs else None

def nuevo(m, espera):
    env = Entorno(m, m.bolsa); r = X.Explicador(env, espera).investigar(); t = r["tramos"][-1]
    # cada afirmación se juzga en el lapso que dice haber comprobado
    hasta = t["comprobado hasta"] if t["comprobado hasta"] is not None else t["hasta"]
    return t["afirma"], t["desde"], hasta, r["hipotesis"], X, env, r

def juzgar(m, afirma, desde, hasta):
    out = {}
    for q in PREGUNTAS:
        real = media(m.historia, desde, hasta, q) if hasta > desde else None
        out[q] = "no afirma" if q not in afirma or real is None else "acierta" if afirma[q] == real else "FALSO"
    return out

def viejo(m):
    """Afirma lo que tienen en común todas las explicaciones que deja en pie al cerrar."""
    env = Entorno(m, m.bolsa); b = V.Explicador(env, True); b.correr(); i = b.i; k = len(i.tramos) - 1; afirma = {}
    es = i.explicaciones()
    for q, e in (("cambio del agua", i._neto(k)), ("deriva del medidor", {f"{V.DESVIO}·{k}": 1}), ("flujo sin declarar", {f"{V.ENTRA}·{k}": 1, f"{V.SALE}·{k}": -1})):
        rs = {i._rango(e, i.supuestos - x) for x in es}
        if len(rs) == 1 and (r := rs.pop()) and r[0] is not None and r[0] == r[1]: afirma[q] = r[0]
    return afirma, i.tramos[k][0], env.ahora, es, None, env, None

def una(t):
    s, quien = t; m = Azar(s)
    def tarde(*_): raise TimeoutError
    signal.signal(signal.SIGALRM, tarde); signal.alarm(LIMITE); t0 = time.time()
    try:
        afirma, a, b, hip, _, env, r = viejo(m) if quien == "anterior" else nuevo(m, quien)
        out = {"juicio": juzgar(m, afirma, a, b), "gasto": float(env.gasto_info), "acciones": len([x for x in env.registro if x["operacion"].startswith("aplicar")]), "afirma": {q: str(v) for q, v in afirma.items()}, "desde": float(a), "hasta": float(b), "oculto": bool(r and r["cambio oculto"])}
    except TimeoutError: out = {"error": "límite de cálculo"}
    except Exception as e: out = {"error": f"{type(e).__name__}: {e}"}
    signal.alarm(0); return s, quien, {**out, "segundos": round(time.time() - t0, 2), "fallas": {k: [None if x is None else float(x) for x in v] for k, v in m.fallas.items()}, "calibra": m.calibra, "bolsa": m.bolsa}

def tabla(todo, filtro=lambda r: True):
    print(f"{'':10}{'pregunta':22}{'acierta':>9}{'no afirma':>11}{'FALSO':>7}")
    for quien, rs in todo.items():
        rs = [r for r in rs.values() if filtro(r)]; bien = [r for r in rs if "juicio" in r]
        for q in PREGUNTAS:
            c = Counter(r["juicio"][q] for r in bien); print(f"{quien:10}{q:22}{c['acierta']:9}{c['no afirma']:11}{c['FALSO']:7}")
        print(f"{'':10}mundos {len(rs)}, con algo falso {sum('FALSO' in r['juicio'].values() for r in bien)}, sin terminar {len(rs) - len(bien)} {dict(Counter(r['error'][:60] for r in rs if 'error' in r))}, gasto medio {sum(r['gasto'] for r in bien) / max(1, len(bien)):.2f}, segundos {sum(r['segundos'] for r in rs) / max(1, len(rs)):.2f}")

if __name__ == "__main__":
    a, n, destino = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; quienes = sys.argv[4:] or ["anterior", "pronto", "tarde"]; todo = {q: {} for q in quienes}
    with Pool(2) as p:
        for s, q, r in p.imap_unordered(una, [(s, q) for q in quienes for s in range(a, a + n)], chunksize=4): todo[q][s] = r
    json.dump(todo, open(destino, "w"), ensure_ascii=False, indent=1); tabla(todo)
    print("\nSolo donde se puede calibrar:"); tabla(todo, lambda r: r["calibra"])
