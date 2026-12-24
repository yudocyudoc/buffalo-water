"""¿Puede alguna secuencia de operaciones separar «deriva y fuga que se tapan» de «el otro medidor deriva»?
Se recorren TODAS las secuencias de hasta 5 operaciones y se comparan las respuestas de los dos mundos.
Desde la raíz de buffalo-lab, junto a los demás:   python gemelos.py
"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from itertools import product
from investigar_solo import *

class OtroDeriva(Mundo):
    """Todo funciona; el segundo medidor de agua se desvía 1 por minuto desde la primera acción."""
    otro = F(0)
    def pasar(self, minutos):
        for _ in range(minutos):
            super().pasar(1); self.otro -= 1 if self.primera else 0
        return self.t, self.nivel + self.error
    def medir(self, que): return super().medir(que) + (self.otro if que == "agua" else 0)

def respuestas(m, secuencia):
    vistas = [m.pasar(2) for _ in range(5)]
    for o in ("bajar desagüe 2", *secuencia):
        if o in ACCIONES: m.intervenir(ACCIONES[o])
        elif o == "calibrar": vistas.append(m.error)            # comparar el medidor habitual con un patrón conocido
        elif o != "esperar": vistas.append(m.medir(o))
        vistas += [m.pasar(2) for _ in range(2)]
    return vistas

if __name__ == "__main__":
    ops = ["agua", "entrada", "desagüe", "esperar", "subir entrada 1", "bajar desagüe 2", "devolver desagüe"]
    tapa = MUNDOS["M5 deriva y fuga se tapan"]
    total = distintas = 0
    for n in range(1, 6):
        for s in product(ops, repeat=n):
            total += 1; distintas += respuestas(tapa(), s) != respuestas(OtroDeriva(), s)
    print(f"secuencias probadas: {total}; con alguna respuesta distinta: {distintas}")
    print("con calibrar:", respuestas(tapa(), ("calibrar",)) != respuestas(OtroDeriva(), ("calibrar",)))
    for nombre, nuevo in (("deriva y fuga", tapa), ("otro medidor deriva", OtroDeriva)):
        for a in ("no hacer nada", "subir entrada 1"):
            m = nuevo(); m.pasar(10); m.intervenir(ACCIONES["bajar desagüe 2"]); m.pasar(10); m.intervenir(ACCIONES[a]); x = m.nivel; m.pasar(10)
            print(f"{nombre:20} si se elige «{a}»: el agua cambia {float(m.nivel - x):+g} en 10 min")
