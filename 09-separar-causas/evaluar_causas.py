"""python evaluar_causas.py desde cuantos dinero   → compara formas de elegir las pruebas. Todas usan la misma lista de causas y las mismas cuentas."""
import random, sys
from multiprocessing import Pool
import causas as C

FORMAS = ["mirar", "guion", "plan", "azar", "activo", "activo y comprueba"]
RAROS = ["agujero en la pared", "a ratos", "va creciendo", "cuadrado del nivel", "tres causas"]
PLAN = [(4., 12., 3000., 20), (12., 4., 3000., 20), (4., 4., 1000., 20)]   # el mejor de 400 planes fijos en las semillas 0 a 79 (buscar_plan)


def sortear(s, raro=None):
    r = random.Random(s); x = lambda: r.uniform(C.MIN, C.MAX); blo = (r.choice(["entrada", "desagüe", "nivel", "calibrar"]),) if r.random() < .25 else ()
    if raro == "tres causas": return {c: x() for c in r.sample(C.CAUSAS[:5], 3)}, None, blo
    if raro: return {}, (raro, r.uniform(1, C.MAX)), blo
    m = r.choice([(), *[(c,) for c in C.CAUSAS] * 2, *[m for m in C.MODOS if len(m) == 2]]); f = {c: x() for c in m}
    if len(m) == 2 and "medidor +" in m and r.random() < 1 / 3: f[m[0]] = f[m[1]]                       # el medidor tapa la pérdida
    return f, None, blo


def correr(a):
    s, raro, forma, dinero, plan = a; f, q, blo = sortear(s, raro); w = C.Mundo(f, q, s, blo, dinero)
    if forma == "plan": C.GUION[1:] = plan
    b = C.investigar(w, {"plan": "guion", "activo y comprueba": "activo"}.get(forma, forma), 2 if forma == "activo y comprueba" else 0, s)
    C.GUION[1:] = NORMAL
    verdad = tuple(c for c in C.CAUSAS if c in f); v = list(b.vivos); n = len(v)
    que = "ninguna de la lista" if not n else "nombra bien" if v == [verdad] and not raro else "nombra mal" if n == 1 else "varias"
    # predecir pruebas que no hizo: ¿cuánto cambia el agua en 20 minutos con otros ajustes?
    r = random.Random(s + 7); p = {"bien": 0, "mal": 0, "no sabe": 0}
    for _ in range(20):
        e, d, h = r.uniform(2, 14), r.uniform(2, 14), r.uniform(800, 3200); real, _ = w.correr(e, d, h, 20); i = b.predecir(e, d, h, 20)
        p["no sabe" if not i or i[1] - i[0] > 20 else "bien" if abs(sum(i) / 2 - real) <= 10 else "mal"] += 1
    return que, n, not raro and n > 0 and verdad not in b.vivos, w.gasto, p


def restar(a):                              # "restar": mide la pérdida en operación normal y supone que siempre será esa
    s, raro = a; f, q, blo = sortear(s, raro); w = C.Mundo(f, q, s, blo); real, _ = w.correr(8., 8., 2000., 20); r = random.Random(s + 7); ok = 0
    for _ in range(20): e, d, h = r.uniform(2, 14), r.uniform(2, 14), r.uniform(800, 3200); ok += abs((e - d) * 20 + real - w.correr(e, d, h, 20)[0]) <= 10
    return ok


NORMAL = C.GUION[1:]

def buscar_plan(po, dinero=40., n=80):      # el rival fuerte: el mejor de 400 planes fijos, elegido en semillas que no se usan para comparar
    r = random.Random(0); op = sorted({p[:4] for p in C.PRUEBAS if p[3] == 20}); mejor = (-1, None)
    for _ in range(400):
        plan = r.sample(op, r.choice([2, 3])); x = po.map(correr, [(s, None, "plan", dinero, plan) for s in range(n)], 20)
        mejor = max(mejor, (sum(a[0] == "nombra bien" for a in x), plan), key=lambda a: a[0])
    return mejor


if __name__ == "__main__":
    with Pool() as po:
        if sys.argv[1] == "plan": print(buscar_plan(po)); sys.exit()
        desde, n, dinero = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
        for raro in [None] + RAROS:
            m = n if not raro else n // 4
            print(f"\n{'CAUSAS DE LA LISTA' if not raro else 'FUERA DE LA LISTA: ' + raro} · {m} mundos · ${dinero:g}")
            print(f"{'':20}{'bien':>7}{'mal':>7}{'varias':>8}{'ninguna':>9}{'quedan':>8}{'gasto':>7}   predice: bien  mal  no sabe")
            print(f"{'restar':20}{'—':>7}{'—':>7}{'—':>8}{'—':>9}{'—':>8}{'':>7}   {sum(po.map(restar, [(s, raro) for s in range(desde, desde + m)])) / m * 5:12.1f}%")
            for f in FORMAS:
                x = po.map(correr, [(s, raro, f, dinero, PLAN) for s in range(desde, desde + m)], 10); c = lambda k: sum(a[0] == k for a in x) / m * 100; p = lambda k: sum(a[4][k] for a in x) / m * 5
                print(f"{f:20}{c('nombra bien'):6.1f}%{c('nombra mal'):6.1f}%{c('varias'):7.1f}%{c('ninguna de la lista'):8.1f}%{sum(a[1] for a in x) / m:8.1f}{sum(a[3] for a in x) / m:7.1f}   {p('bien'):12.1f}%{p('mal'):5.1f}%{p('no sabe'):6.1f}%" + (f"   borró la verdadera: {sum(a[2] for a in x)}" if any(a[2] for a in x) else ""))
