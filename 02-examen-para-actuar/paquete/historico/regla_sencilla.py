"""Regla sencilla para comparar con E1. Actuar, esperar H, medir el agua con el otro medidor y compensar lo que falte.
Con calibrar: si los dos medidores no coinciden, se calibra el habitual ($2). Si está bien, se le cree; si no, se le cree al otro.
Desde la raíz de buffalo-lab, junto a los demás archivos:   python regla_sencilla.py
"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from investigar_solo import *
from gemelos import OtroDeriva

H, CALIBRAR = 10, 2
EFECTO = {"no hacer nada": 0, "subir entrada 1": 1, "bajar desagüe 2": 2, "devolver desagüe": -2}

class OtroFijo(Mundo):
    def medir(self, que): return super().medir(que) - (7 if que == "agua" else 0)

TODOS = {**MUNDOS, "M9 el otro marca 7 de menos": OtroFijo, "M11 el otro medidor deriva": OtroDeriva}

def sencilla(m, calibrar):
    lecturas = [m.pasar(2)[1] for _ in range(5)]
    balance, gasto, pasos, a_quien = (lecturas[-1] - F(100)) / 10, 0, [], None
    base = {"habitual": lecturas[-1], "otro": lecturas[-1]}
    for _ in range(4):
        sirve = [a for a, e in EFECTO.items() if e == -balance]
        if not sirve: pasos.append(f"sin acción para {float(balance):g}"); break
        if sirve[0] == "no hacer nada": pasos.append("cierra"); break
        m.intervenir(ACCIONES[sirve[0]]); gasto += ACCIONES[sirve[0]].costo; pasos.append(sirve[0])
        ahora = {"habitual": m.pasar(H)[1], "otro": m.medir("agua")}; gasto += COSTOS["agua"]; pasos.append("esperar y medir agua")
        if calibrar and a_quien is None and ahora["habitual"] != ahora["otro"]:
            gasto += CALIBRAR; a_quien = "habitual" if m.error == 0 else "otro"; pasos.append(f"calibrar: creer al {a_quien}")
        q = a_quien or "otro"
        balance, base = (ahora[q] - base[q]) / H, ahora
    antes = m.nivel; m.pasar(H)
    return gasto, float(m.nivel - antes), pasos

if __name__ == "__main__":
    for n, nuevo in TODOS.items():
        for c in (False, True): print(f"{n:30} {'con calibrar' if c else 'sin calibrar':13}", *sencilla(nuevo(), c))
