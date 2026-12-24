"""Ensayo de factibilidad de E1. No es la implementación ni un examen: los mundos son los conocidos.
Desde la raíz de buffalo-lab, junto a investigar_solo.py:   python e1_factible.py
"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from copy import copy
from investigar_solo import *

H = 10                                    # horizonte del objetivo

def con(i, q, v):
    j = copy(i); j.medidas = list(i.medidas); j.medir(q, v); return j

def posibles(i, q):
    a, b = i.vale(q)
    if a is not None and a == b: vs = [a - 3, a - 1, a + 1, a + 3]
    else: vs = [F(0), F(1), F(3), F(5), F(8)]
    return [v for v in vs if v >= 0]

def puede_desmentir(i, q):
    antes = i.decidir(OBJETIVO).acciones
    for v in posibles(i, q):
        j = con(i, q, v)
        if j.decidir(OBJETIVO).acciones != antes or con(j, q, v).decidir(OBJETIVO).acciones != antes: return True
    return False

def investigar_e1(m, reserva, reabrir=True):
    i = Investigacion(Sistema("agua", ["entrada"], ["desagüe"], COSTOS, ACCIONES, 200), [(0, m.nivel)] + [m.pasar(2) for _ in range(5)])
    pasos, gasto, extra, frescas, desde, ultimas = [], 0, 0, set(), None, []
    def medir(q, por):
        nonlocal gasto, extra
        previsto = i.vale(q); v = m.medir(q)
        i.medir(q, v); gasto += COSTOS[q]; extra += COSTOS[q] * (por != "falta"); frescas.add(q); ultimas.append((q, v)); pasos.append(f"{por}: {q}")
        rara = not (previsto[0] is not None and previsto[1] is not None and previsto[0] <= v <= previsto[1]) and None not in previsto
        if rara and reabrir:                       # lo que se adopte por esta sorpresa es nuevo: vuelve a pasar por la espera y la comprobación
            desde_cero()
        return rara
    def desde_cero():
        nonlocal desde
        if desde is not None: desde = i.ahora
        frescas.clear()
    def esperar(minutos):
        for _ in range(minutos // 2): i.leer(*m.pasar(2))
        frescas.clear(); pasos.append(f"esperar {minutos}")
    for _ in range(25):
        c = cierre(i, OBJETIVO)
        if "insuficiencia estructural" in c["actuar"]["razones"]: return pasos, gasto, "falta una pieza", m
        if p := c["actuar"]["pendiente"]: medir(min(p["medir"], key=COSTOS.get), "falta"); continue
        d = i.decidir(OBJETIVO)
        if not d.acciones:
            p = c["explicar"]["pendiente"]
            if p and "medir" in p: medir(min(p["medir"], key=COSTOS.get), "falta"); continue
            if desde is not None and i.ahora - desde < 2 * H: esperar(H); medir("agua", "falta"); continue
            return pasos, gasto, "sin acción asegurada", m
        if d.acciones[0] != "no hacer nada":
            a = d.acciones[0]; i.aplicar(a); m.intervenir(ACCIONES[a]); gasto += ACCIONES[a].costo; desde = i.ahora; frescas.clear(); pasos.append(f"aplicar {a}")
            for _ in range(3): i.leer(*m.pasar(2))
            continue
        # aquí Buffalo cerraría: comprobación de cierre
        if i.ahora - desde < H: esperar(H - int(i.ahora - desde)); continue
        faltan = [q for q in sorted(COSTOS, key=COSTOS.get) if q not in frescas and puede_desmentir(i, q)]
        if not faltan: return pasos, gasto, "cierre comprobado: " + " / ".join(contar(i, e) for e in i.explicaciones()[:3]), m
        if extra + COSTOS[faltan[0]] > reserva: return pasos, gasto, f"cierre sin comprobar: {faltan}", m
        if medir(faltan[0], "comprobar") and extra < reserva: medir(faltan[0], "repetir")
    return pasos, gasto, "no terminó", m

class OtroMalo(Mundo):
    """Todo funciona, pero el segundo medidor de agua marca 7 de menos."""
    def medir(self, que): return super().medir(que) - (7 if que == "agua" else 0)

MUNDOS = {**MUNDOS, "M9 el otro medidor está mal": lambda: OtroMalo()}

def tarea(k):
    n, r, ab = k; t = time.time()
    try: p, g, fin, m = investigar_e1(MUNDOS[n](), r, ab)
    except Exception as e: return k, repr(e)
    a = m.nivel; m.pasar(H)
    return k, (fin, g, p, "cambio real después", float(m.nivel - a), f"{time.time()-t:.0f}s")

if __name__ == "__main__":
    # Gemelos: fuga según el nivel contra fuga que se apaga con el tiempo, mismas lecturas hasta cambiar el nivel
    def corre(fuga):
        n, out = F(80), []
        for t in range(24):
            entra = 4 if t >= 12 else 0             # en el minuto 12 se sube la entrada
            n += entra - fuga(n, t); out.append(n)
        return out
    A, B = corre(lambda n, t: n / 40), corre(lambda n, t: F(2) * F(39, 40) ** t)
    print("iguales antes del cambio:", A[:12] == B[:12], "| 12 min después:", float(A[-1]), float(B[-1]))
    with Pool(2) as p:
        for k, r in p.imap(tarea, [("M5 deriva y fuga se tapan", 6, False)] + [(n, 6, True) for n in MUNDOS if not n.startswith("M6")] + [(n, 0, True) for n in ("M1 funciona", "M5 deriva y fuga se tapan")] + [("M6 deriva y fuga se suman", 6, True)]): print(k, r, flush=True)
