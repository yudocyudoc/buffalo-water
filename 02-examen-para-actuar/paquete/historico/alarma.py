"""Segunda sonda: al cerrar «actuar», una comprobación barata que podría desmentir el cierre, y se reabre si no cuadra.
Comprobación: esperar 10 minutos leyendo, y medir el agua con el otro instrumento ($1; si contradice, se repite una vez, otro $1).
Desde la raíz de buffalo-lab:   python alarma.py      (junto a investigar_solo.py)
"""
import json, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from investigar_solo import *

def con_alarma(mundo, repetir):
    i = Investigacion(Sistema("agua", ["entrada"], ["desagüe"], COSTOS, ACCIONES, 200), [(0, mundo.nivel)] + [mundo.pasar(2) for _ in range(5)])
    pasos, gasto, comprobado = [], 0, False
    def medir(q):
        nonlocal gasto
        i.medir(q, mundo.medir(q)); gasto += COSTOS[q]; pasos.append(f"medir {q}")
    fin = "turnos"
    for _ in range(14):
        c = cierre(i, OBJETIVO)
        if "insuficiencia estructural" in c["actuar"]["razones"]:
            fin = "insuficiencia estructural"; break
        if p := c["actuar"]["pendiente"]:
            medir(min(p["medir"], key=COSTOS.get)); comprobado = False; continue
        d = i.decidir(OBJETIVO)
        if not d.acciones:
            p = c["explicar"]["pendiente"]             # antes de rendirse, lo que serviría para explicar
            if p and "medir" in p:
                medir(min(p["medir"], key=COSTOS.get)); pasos[-1] += " (antes de rendirse)"; continue
            fin = "ninguna acción asegurada"; break
        if d.acciones[0] != "no hacer nada":
            a = d.acciones[0]
            i.aplicar(a); mundo.intervenir(ACCIONES[a]); gasto += ACCIONES[a].costo; pasos.append(f"aplicar: {a}"); comprobado = False
            for _ in range(3): i.leer(*mundo.pasar(2))
            continue
        if comprobado:
            fin = "; ".join(c["actuar"]["razones"]); break
        for _ in range(5): i.leer(*mundo.pasar(2))
        pasos.append("esperar 10")
        previsto = i.vale("lectura")
        medir("agua"); comprobado = True
        if repetir and mundo.medir("agua") != i.lecturas[-1][2]:
            medir("agua")
    e = [contar(i, x) for x in i.explicaciones()]
    antes = mundo.nivel; mundo.pasar(10)
    return {"pasos": pasos, "gasto": gasto, "cierre": fin, "explicaciones": len(e), "ej": e[:3], "cambio_real_despues": float(mundo.nivel - antes)}

def tarea(k):
    n, r = k
    try: return k, con_alarma(MUNDOS[n](), r)
    except Exception as e: return k, {"error": repr(e)}

if __name__ == "__main__":
    # M5 midiéndolo todo: ¿estaba la historia verdadera entre las alternativas declaradas?
    m = MUNDOS["M5 deriva y fuga se tapan"]()
    i = Investigacion(Sistema("agua", ["entrada"], ["desagüe"], COSTOS, ACCIONES, 200), [(0, m.nivel)] + [m.pasar(2) for _ in range(5)])
    for q in COSTOS: i.medir(q, m.medir(q))
    i.aplicar("bajar desagüe 2"); m.intervenir(ACCIONES["bajar desagüe 2"])
    for _ in range(3): i.leer(*m.pasar(2))
    for q in COSTOS: i.medir(q, m.medir(q))
    print("M5 midiendo todo. Preferida:", [contar(i, e) for e in i.explicaciones()], "\nAlternativas:", [contar(i, e) for e in i.alternativas()])
    print("supone:", cierre(i, OBJETIVO)["explicar"], flush=True)
    with Pool(2) as p:
        for k, r in p.imap(tarea, [(n, r) for r in (False, True) for n in MUNDOS]):
            print(k, json.dumps(r, ensure_ascii=False), flush=True)
