"""python evaluar_buffalo.py desde cuantos dinero   → Buffalo (con su núcleo) contra rivales que no lo usan.

  resta y ajuste   el rival fuerte: un plan fijo largo y un ajuste de mínimos cuadrados; nombra el conjunto más chico de causas que cuadra
  lista            `causas.py`, el método aparte de la primera versión, con dos pruebas extra
Todos se juzgan igual. Una causa verdadera menor que 0.5 no cuenta como error si se omite."""
import itertools, random, signal, sys
from multiprocessing import Pool
import numpy as np
import buffalo_causas as B, causas as C
from evaluar_causas import RAROS, sortear

JUNTA = {"medidor +": "medidor", "medidor -": "medidor"}; PIEZAS = B.PIERDE + ["medidor"]
LARGO = [(8, 8, 2000), (12, 8, 2000), (12, 12, 2000), (12, 12, 3000), (4, 12, 1000)]           # mueve una cosa a la vez y no regresa


def ajuste(w):
    k = "calibrar" not in w.bloqueado; A, y = [], []; pruebas = []
    for e, d, n in LARGO:
        p = (e, d, n, 20, k)
        if not w.se_puede(p): continue
        a, m = w.probar(p); pruebas.append(p); medio = n + (a if k else m) / 2
        fila = [-20 * medio / 2000, -20, -20 * d / 8, -20 * e / 8]
        if k: A.append(fila + [0]); y.append(a - (e - d) * 20)
        A.append(fila + [20]); y.append(m - (e - d) * 20)
    A, y = np.array(A), np.array(y)
    for n in range(6):
        ok = []
        for s in itertools.combinations(range(5), n):
            x = np.linalg.lstsq(A[:, s], y, rcond=None)[0] if n else np.zeros(0); r = y - (A[:, s] @ x if n else 0)
            if abs(r).max() <= 2.5 and all(v > 0 or j == 4 for v, j in zip(x, s)): ok.append((float(r @ r), s, x))
        if ok:
            ok.sort(key=lambda q: q[0])
            # si otro conjunto del mismo tamaño ajusta casi igual, no se sabe cuál
            return ({PIEZAS[j] for j in ok[0][1]}, ok[0]) if len(ok) == 1 or ok[1][0] > 4 * ok[0][0] + 2 else (None, None)
    return set(), None


def tarde(*_): raise TimeoutError


def correr(a):
    s, raro, forma, dinero, tamano = a; f, q, blo = sortear(s, raro)
    if tamano: r = random.Random(s); f = {c: r.uniform(*tamano) for c in f}
    w = C.Mundo(f, q, s, blo, dinero); verdad = {JUNTA.get(c, c) for c, x in f.items()}; grandes = {JUNTA.get(c, c) for c, x in f.items() if x >= .5}
    if forma == "Buffalo":
        signal.signal(signal.SIGALRM, tarde); signal.alarm(20)          # el núcleo se atora con cuatro causas en juego: a los 20 segundos cuenta como «no sabe»
        try: i, n = B.investigar(w)
        except TimeoutError: return "no terminó", w.gasto
        finally: signal.alarm(0)
        dice = None if n is None else {B.CAUSA[x] for x in n}; nada = i.sin_pieza()
    elif forma == "lista":
        b = C.investigar(w, "activo", 2, s); v = list(b.vivos); nada = not v; dice = {JUNTA.get(c, c) for c in v[0]} if len(v) == 1 else None
    else: dice, det = ajuste(w); nada = dice == set() and det is None and bool(f or q); dice = None if nada else dice
    return ("nada cuadra" if nada else "no sabe" if dice is None else "bien" if not q and grandes <= dice <= verdad else "mal"), w.gasto


if __name__ == "__main__":
    desde, n, dinero = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    casos = [("CAUSAS CONOCIDAS, tamaños 0.5 a 4", None, None, n), ("CAUSAS CONOCIDAS, tamaños 4 a 8", None, (4, 8), n // 2), ("CAUSAS CONOCIDAS, tamaños 0.1 a 0.5", None, (.1, .5), n // 2), ("TRES CAUSAS A LA VEZ", "tres causas", None, n // 2)]
    casos += [("CAUSA DESCONOCIDA: " + r, r, None, n // 2) for r in RAROS[:4]]
    with Pool() as po:
        for t, raro, tam, m in casos:
            print(f"\n{t} · {m} mundos · ${dinero:g}\n{'':16}{'bien':>8}{'mal':>8}{'no sabe':>9}{'nada cuadra':>13}{'gasto':>8}", flush=True)
            for f in ("Buffalo", "lista", "resta y ajuste"):
                x = po.map(correr, [(s, raro, f, dinero, tam) for s in range(desde, desde + m)], 5); c = lambda k: sum(a[0] == k for a in x) / m * 100
                print(f"{f:16}{c('bien'):7.1f}%{c('mal'):7.1f}%{c('no sabe') + c('no terminó'):8.1f}%{c('nada cuadra'):12.1f}%{sum(a[1] for a in x) / m:8.1f}" + (f"   sin terminar: {sum(a[0] == 'no terminó' for a in x)}" if any(a[0] == 'no terminó' for a in x) else ""), flush=True)
