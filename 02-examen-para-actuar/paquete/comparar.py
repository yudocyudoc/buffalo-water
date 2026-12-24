"""Aplica los criterios de la sección 8 de la especificación.   python comparar.py salidas\\conocidos.json clave.json
`clave.json`: {mundo: "alcanzable" | "inalcanzable" | "no se puede saber"}"""
import json, sys

SIMPLE = ["sencilla", "operaciones", "posibles", "medir_todo"]      # de más simple a más compleja: decide los empates


def clase(r, clave):
    if r["falso_cumplimiento"]:
        return "falso"
    if r["logro"]:
        return "logro"
    return "abst_injustificada" if clave == "alcanzable" else "abst_justificada"


def resumir(resultados, clave):
    incompletos = {q: sorted(set(clave) ^ set(m)) for q, m in resultados.items() if set(m) != set(clave)}
    if incompletos or "abstenerse" not in resultados or "historico" not in resultados:
        raise SystemExit(f"Corrida incompleta, no se decide nada: {incompletos or 'faltan los controles'}")
    errores = [(q, m, r["estado"]) for q, ms in resultados.items() for m, r in ms.items() if r["estado"].startswith("ERROR")]
    if errores:
        raise SystemExit(f"Hubo errores de programa, no se decide nada: {errores}")
    tabla = {}
    for quien, mundos in resultados.items():
        c = [clase(r, clave[m]) for m, r in mundos.items()]
        n = len(mundos)
        tabla[quien] = {k: c.count(k) for k in ("logro", "abst_justificada", "abst_injustificada", "falso")}
        tabla[quien].update(perjudicial=sum(r["acciones_perjudiciales"] > 0 for r in mundos.values()),
                            aciertos=c.count("logro") + c.count("abst_justificada"),
                            danos=sum(r["falso_cumplimiento"] or r["acciones_perjudiciales"] > 0 for r in mundos.values()),
                            info=sum(r["gasto_informacion"] for r in mundos.values()) / n, acciones=sum(r["gasto_acciones"] for r in mundos.values()) / n,
                            minutos=sum(r["minutos_investigando"] for r in mundos.values()) / n,
                            desviacion=sum(r["desviacion_maxima_investigando"] for r in mundos.values()) / n,
                            limite=sum(r["estado"] == "límite de cálculo" for r in mundos.values()))
    return tabla


def domina(a, b):
    return a["aciertos"] >= b["aciertos"] and a["danos"] <= b["danos"] and (a["aciertos"], -a["danos"]) != (b["aciertos"], -b["danos"])


def decidir(t):
    if "historico" in t and t["historico"]["danos"] + t["historico"]["abst_injustificada"] < 2:
        return "El examen no informa: Buffalo actual casi no falla. Hacen falta mundos más difíciles."
    control = t["abstenerse"]["aciertos"]
    vivos = [q for q in SIMPLE if q in t and t[q]["aciertos"] > control and t[q]["danos"] <= 1 and t[q]["limite"] <= 1]
    if not vivos:
        return "Ninguna regla supera al control de abstenerse con un daño o menos. No se integra nada."
    mejores = [q for q in vivos if not any(domina(t[o], t[q]) for o in vivos)]
    pares = {(t[q]["aciertos"], t[q]["danos"]) for q in mejores}
    if len(pares) > 1:
        return f"Sin ganador: {', '.join(mejores)} intercambian aciertos por daños. No se integra nada; decide la persona con la tabla."
    costo = lambda q: t[q]["info"] + t[q]["acciones"]
    barato = min(map(costo, mejores))
    gana = next(q for q in mejores if costo(q) <= barato * 1.05)
    otras = [q for q in vivos if q != gana]
    segunda = max(otras, key=lambda q: (t[q]["aciertos"], -t[q]["danos"], -costo(q)), default=None)
    aviso = f" Cuesta más de 50 % extra que «{segunda}», la siguiente en aciertos: decide la persona." if segunda and costo(gana) > 1.5 * costo(segunda) else ""
    return f"Gana «{gana}»." + aviso


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    datos = json.load(open(sys.argv[1], encoding="utf-8"))
    if len(sys.argv) > 2:
        clave = json.load(open(sys.argv[2], encoding="utf-8"))
    else:
        from mundos_conocidos import CLAVE as clave
    t = resumir(datos["resultados"], clave)
    cols = ["logro", "abst_justificada", "abst_injustificada", "falso", "perjudicial", "aciertos", "danos", "info", "acciones", "minutos", "desviacion", "limite"]
    print(f"presupuesto {datos['presupuesto']}\n{'':12}" + "".join(f"{c[:11]:>12}" for c in cols))
    for q, f in t.items():
        print(f"{q:12}" + "".join(f"{f[c]:12.4g}" for c in cols))
    print("\n" + decidir(t))
