"""Dos mundos que ninguna operación separa sin una referencia externa. Mismo contrato que el examen: solo `esperar` avanza el tiempo.

Demostración (para cualquier secuencia, no solo las probadas). Sea s = minutos desde la primera acción.
  A: fuga de 1 y el habitual sube 1 por minuto de más.   B: sin fuga y el otro medidor baja 1 por minuto de más.
  Los flujos entrada y desagüe solo dependen de las acciones, así que son iguales. Entonces el nivel cumple V_A = V_B - s.
  habitual:  A lee V_A + s = V_B ;  B lee V_B            iguales
  otro:      A lee V_A           ;  B lee V_B - s = V_A  iguales
  Todas las respuestas coinciden en cada instante, luego coinciden para toda secuencia.
Vale mientras ningún recipiente se vacíe ni se llene, los ritmos sean iguales y opuestos, y empiecen a la vez.
`calibrar` compara el habitual con el nivel real: da s en A y 0 en B. Por eso los separa.
"""
from itertools import product
from entorno import Entorno
from mundos_conocidos import MUNDOS

OPS = ["agua", "entrada", "desagüe", "esperar", "subir entrada 1", "bajar desagüe 2", "devolver desagüe", "cerrar desagüe"]


def respuestas(clase, secuencia):
    env = Entorno(clase(), 10**6)
    vistas = list(env.lecturas)
    for o in secuencia:
        if o == "esperar": vistas += env.esperar(2)
        elif o == "calibrar": vistas.append(env.calibrar())
        elif o in env.costos: vistas.append(env.medir(o))
        else: env.aplicar(o)
    return vistas


if __name__ == "__main__":
    A, B = MUNDOS["M13 A sin calibrar"], MUNDOS["M14 B sin calibrar"]
    total = distintas = 0
    for n in range(1, 6):
        for s in product(OPS, repeat=n):
            total += 1; distintas += respuestas(A, s) != respuestas(B, s)
    print(f"secuencias de 1 a 5 operaciones: {total}; distintas: {distintas}")
    s = ["bajar desagüe 2", *["esperar"] * 5, "calibrar"]
    print("con calibrar se separan:", respuestas(MUNDOS["M5 A: deriva y fuga se tapan"], s) != respuestas(MUNDOS["M11 B: el otro deriva"], s))
