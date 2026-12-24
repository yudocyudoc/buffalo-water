"""Las tres reglas aplicadas a mano, con el núcleo como calculadora. No cambia Buffalo. Reglas fijadas ANTES de correr, iguales para todos:
 0. Antes de actuar, calibrar: la tendencia depende de un solo medidor (Mayo y Spanos).
 1. PREFERIR no decide nada: se conservan TODAS las explicaciones mínimas por inclusión, tengan las fallas que tengan.
 2. EXCLUIR solo lo que una observación contradice.
 3. ELEGIR: entre medir ahora o esperar 2..H y calibrar, lo que más separa a todas las que siguen, por peso gastado (cada una pesa igual).
 4. Si todo sale como se esperaba, calibrar de todos modos: dos fallas opuestas darían lo mismo (Bartyś).
 5. Si las lecturas cambian de pendiente a mitad del tramo, partir el tramo ahí (KEKADA: delimitar la sorpresa).
 Se para cuando ninguna operación pagable separa nada."""
import sys, math, time; sys.path[:0] = ["Buffalo-E1-v0.2.1"]
from calificar import *
from prototipos.nivel0.nucleo import CONSTANTES, Accion, Investigacion
from prototipos.nivel0.algebra import suma
from prototipos.nivel0.relato import contar

def todas(i, seg=60):
    out, t = [], time.time()
    for nivel in i._formas({CONSTANTES}):
        out += nivel
        if time.time() - t > seg: return out, True
    return out, False
def hechos(i, e):
    return tuple(i._rango({f"{q}·{k}": 1}, i.supuestos - e) for q in [ENTRA, SALE, DESVIO, *i.sistema.flujos] for k in range(len(i.tramos))) + (i._rango({"error fijo": 1}, i.supuestos - e),)
def separa(a, b): return (a[1] is not None and b[0] is not None and a[1] < b[0]) or (b[1] is not None and a[0] is not None and b[1] < a[0])
def info(rs): return sum(math.log2(len(rs) / sum(not separa(a, b) for b in rs)) for a in rs) / len(rs)

def opciones(env, i, es):
    k, ops = len(i.tramos) - 1, []
    for q in i.sistema.flujos:
        ops.append((info([i._rango({f"{q}·{k}": 1}, i.supuestos - e) for e in es]), env.costos[q], q, 0))
    for d in range(0, int(env.H) + 1, 2):
        c = env.costo_minuto * d + env.costo_calibrar
        x = i._nivel(i.ahora + d, k)[0]
        ops.append((info([i._rango(x, i.supuestos - e) for e in es]), c, "calibrar", d))
    return sorted((o for o in ops if o[0] > 1e-9 and env.gasto_info + o[1] <= env.presupuesto), key=lambda o: (-o[0] / float(o[1]), o[3]))

class Mano(Explicador):
    def __init__(s, env): super().__init__(env, False); s.patrones_, s.meds, s.acc = [], [], []
    def esperar(s, m, por=""):
        for t, v in s.env.esperar(m, por): s.i.leer(t, v)
        s.partir()
    def partir(s):
        """Rehace la investigación con un tramo más donde cambia la pendiente."""
        L = s.env.lecturas; cortes = {t: a for t, a in s.acc}
        for (t0, a), (t1, b), (t2, c) in zip(L, L[1:], L[2:]):
            if (b - a) / (t1 - t0) != (c - b) / (t2 - t1) and t1 not in cortes: cortes[t1] = "no hacer nada"; print(f"   ** la pendiente cambia en el minuto {t1}: se parte el tramo")
        if len(cortes) == len(s.i.tramos) - 1: return
        ev = [(t, 0, "leer", v) for t, v in L] + [(t, 2, "acc", a) for t, a in cortes.items()] + [(t, 1 + 2 * d, q, v) for t, d, q, v in s.meds]
        i = e1.ConPatron(s.i.sistema, L[:1])
        for t, _, q, v in sorted(ev, key=lambda x: (x[0], x[1]))[1:]:
            if q == "leer": i.leer(t, v)
            elif q == "acc": i.aplicar(v)
            elif q == "patrón": i.patron(v)
            else: i.medir(q, v)
        s.i, s.acc = i, sorted(cortes.items())
    def medir_(s, q):
        d = int(any(t == s.env.ahora for t, _ in s.acc))
        if q == "calibrar": v = s.env.calibrar(); s.i.patron(v); s.meds.append((s.env.ahora, d, "patrón", v))
        else: v = s.env.medir(q); s.i.medir(q, v); s.meds.append((s.env.ahora, d, q, v))
        print(f"   {q} en t={s.env.ahora}: {float(v):g}" + (f" (error {float(s.env.habitual - v):g})" if q == "calibrar" else "") + f"   gasto {float(s.env.gasto_info):g}")

import investigadores as e1
def aplicar(m, presupuesto=None):
    w = cargar("mundos_e1.py")[m](); env = Entorno(w, presupuesto or w.presentacion()["presupuesto"]); b = Mano(env); print(f"\n===== {m}  presupuesto {env.presupuesto}  H {env.H}  costos {({k: str(v) for k, v in env.costos.items()})} calibrar {env.costo_calibrar} espera {env.costo_minuto}/min")
    b.medir_("calibrar")
    while p := b.i.decidir(b.obj).medir: b.medir_(min(p[0], key=env.costos.get))
    a = b.i.decidir(b.obj).acciones[0]
    if env.acciones[a]["cambia"]: env.aplicar(a); b.i.aplicar(a); b.acc.append((env.ahora, a)); print("   aplicar", a)
    b.esperar(env.H); print(f"   esperar {env.H}: lecturas", [float(v) for _, v in env.lecturas[-int(env.H) // 2:]], f"gasto {float(env.gasto_info):g}")
    for _ in range(12):
        es, corte = todas(b.i); g = {hechos(b.i, e) for e in es}; tam = {n: sum(len(e) == n for e in es) for n in sorted({len(e) for e in es})}
        print(f"   -> {len(es)} explicaciones {tam}, {len(g)} hechos distintos{' (búsqueda cortada)' if corte else ''}")
        if es == [frozenset()]:
            if any(t == env.ahora and q == "patrón" for t, _, q, _ in b.meds) : break
            if env.gasto_info + env.costo_calibrar > env.presupuesto: print("   sin dinero para comprobar"); break
            b.medir_("calibrar"); continue
        ops = opciones(env, b.i, es)
        print("      opciones (separa bits, costo):", "; ".join(f"{'esperar %d y ' % d if d else ''}{q} {x:.2f}/{float(c):g}" for x, c, q, d in ops[:4]) or "ninguna pagable separa")
        if not ops: break
        _, _, q, d = ops[0]
        if d: b.esperar(d)
        b.medir_(q)
    bal = {b.i._rango(b.i._neto(len(b.i.tramos) - 1), b.i.supuestos - e) for e in es}
    print("   FINAL", len(es), "explicaciones; balance según ellas:", sorted({(None if x is None else float(x), None if y is None else float(y)) for x, y in bal}, key=str), "real", float(env._real()["balance"]))
    v = {q: [] for q in (SALE, ENTRA, DESVIO)}
    for e in es[:12]: print("     ·", contar(b.i, e))
    # la verdad, solo para calificar
    real = [e for e in es if b.i._rango({f"{SALE}·{len(b.i.tramos)-1}": 1}, b.i.supuestos - e) == (w._l * w._u,) * 2 and b.i._rango({f"{DESVIO}·{len(b.i.tramos)-1}": 1}, b.i.supuestos - e) == (w._r * w._u,) * 2 and b.i._rango({"error fijo": 1}, b.i.supuestos - e) == (0, 0) and all(dentro(x, b.i._rango({f"{q}·{len(b.i.tramos)-1}": 1}, b.i.supuestos - e)) for q, x in (("entrada", w._a * w._u), ("desagüe", w._d * w._u)))]
    print("   ¿la verdadera sigue en pie?", len(real), "| gasto", float(env.gasto_info), "| minutos", float(env.ahora - env._t0)); return b

if __name__ == "__main__":
    for m in sys.argv[1:]: aplicar(m)
