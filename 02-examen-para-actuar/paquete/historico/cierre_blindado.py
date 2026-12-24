"""Regla de McSherry llevada al recipiente: no cerrar si algún resultado POSIBLE de lo que falta medir cambiaría la acción.
Buffalo hoy solo mira los resultados que predicen las explicaciones en pie. Aquí se prueban también los que ninguna predice.
Desde la raíz de buffalo-lab, junto a investigar_solo.py:   python cierre_blindado.py
"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from copy import copy
from investigar_solo import *

def con(i, q, valor):
    """La misma investigación si además se midiera q y diera ese valor."""
    j = copy(i); j.medidas = list(i.medidas); j.medir(q, valor)
    return j

def estado(nombre, con_flujos=False):
    m = MUNDOS[nombre]()
    i = Investigacion(Sistema("agua", ["entrada"], ["desagüe"], COSTOS, ACCIONES, 200), [(0, m.nivel)] + [m.pasar(2) for _ in range(5)])
    if con_flujos:
        for q in COSTOS: i.medir(q, m.medir(q))
    i.aplicar("bajar desagüe 2"); m.intervenir(ACCIONES["bajar desagüe 2"])
    for _ in range(3): i.leer(*m.pasar(2))
    if con_flujos:
        for q in ("entrada", "desagüe"): i.medir(q, m.medir(q))
    return i, m

def que_podria_cambiar(i):
    antes, r = i.decidir(OBJETIVO).acciones, {}
    for q in COSTOS:
        bajo, alto = i.vale(q)
        valores = [bajo + d for d in (-6, -3, -1, 1, 3, 6)] if q == "agua" else [F(v) for v in (0, 1, 2, 3, 4, 5, 6, 8, 10)]
        for v in valores:
            if v == bajo == alto: continue                 # lo que ya se espera no desmiente nada
            j = con(i, q, v)
            una = j.decidir(OBJETIVO).acciones
            k = con(j, q, v)           # el mismo resultado, repetido
            dos = k.decidir(OBJETIVO).acciones
            r.setdefault(q, []).append((float(v), una != antes, dos != antes))
    return antes, r

if __name__ == "__main__":
    for con_flujos in (False, True):
        print("\n== Flujos medidos antes y después:", "sí" if con_flujos else "no")
        for n in ("M1 funciona", "M5 deriva y fuga se tapan"):
            i, m = estado(n, con_flujos)
            a, r = que_podria_cambiar(i)
            print(n, "| cerraría con:", a, cierre(i, OBJETIVO)["actuar"]["razones"])
            for q, v in r.items():
                print(f"   {q} (${COSTOS[q]}): resultados que la harían dudar: {sum(x for _, x, _ in v)} de {len(v)};  si se repiten: {sum(x for *_, x in v)} de {len(v)}")
