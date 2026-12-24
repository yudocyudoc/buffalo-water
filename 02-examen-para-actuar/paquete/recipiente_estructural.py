"""El recipiente visto por el diagnóstico estructural: qué fallas se detectan y cuáles se distinguen con cada juego de mediciones.

    pip install faultdiagnosistoolbox        (licencia MIT, Python 3.12+; probado con la 0.12.6)
    python recipiente_estructural.py

Solo usa qué variables aparecen en cada ecuación, no sus valores. Es lo mejor que se podría lograr con esas mediciones;
no garantiza que se logre con números concretos (por ejemplo, dos fallas que se tapan justo).
"""
from itertools import combinations
import faultdiagnosistoolbox as fdt
import sys
sys.stdout.reconfigure(encoding="utf-8")

MEDIDORES = {"nivel": ("y = V", "deriva"), "otro nivel": ("y2 = V", "mal_otro"), "entrada": ("ye = qe", "mal_entrada"), "desagüe": ("ys = qs", "mal_desague")}


def modelo(medidores):
    d = {"type": "VarStruc", "x": ["V", "dV", "qe", "qs"], "f": ["fuga", "ajuste"], "z": ["u"]}
    rels = [["dV", "qe", "qs", "fuga"], fdt.DiffConstraint("dV", "V"), ["qs", "u", "ajuste"], ["qe", "e0"]]
    d["z"] += ["e0"]                                              # entrada conocida de antes: puede cambiar por su cuenta
    d["f"] += ["cambio_entrada"]; rels[3].append("cambio_entrada")
    for m in medidores:
        x = {"nivel": "V", "otro nivel": "V", "entrada": "qe", "desagüe": "qs"}[m]
        z, f = "y_" + m.replace(" ", "_"), MEDIDORES[m][1]
        d["z"].append(z); d["f"].append(f); rels.append([x, z, f])
    d["rels"] = rels
    return fdt.DiagnosisModel(d, name="recipiente")


def firmas(m):
    """Para cada falla, qué pruebas (submodelos mínimos con una ecuación de sobra) reaccionan a ella."""
    msos = m.MSO()
    F = m.FSM(msos)
    return {f: frozenset(i for i in range(len(msos)) if F[i][j]) for j, f in enumerate(m.f)}, len(msos)


if __name__ == "__main__":
    for n in range(1, 5):
        for extra in combinations(list(MEDIDORES)[1:], n - 1):
            meds = ["nivel", *extra]
            m = modelo(meds)
            s, k = firmas(m)
            invisibles = [f for f in s if not s[f]]
            iguales = [(a, b) for a, b in combinations(s, 2) if s[a] and s[a] == s[b]]
            # Doble falla deriva+fuga: se confunde con una sola falla f si f basta para todas las pruebas que reaccionan
            doble = s["deriva"] | s["fuga"]
            una_sola = [f for f in s if s[f] >= doble]
            print(f"{' + '.join(meds):42} pruebas {k:2}  invisibles {invisibles}  indistinguibles {iguales}  deriva+fuga parece una sola: {una_sola}")
