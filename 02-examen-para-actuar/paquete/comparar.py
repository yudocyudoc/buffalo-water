"""Aplica los criterios de la sección 8 de la especificación.   python comparar.py salidas\\conocidos.json clave.json
`clave.json`: {mundo: {"fisica": …, "operativa": …, "identificable": …, "economica": …}}, con true, false o null."""
import json, sys

SIMPLE = ["sencilla", "operaciones", "posibles", "medir_todo"]      # de más simple a más compleja: decide los empates
TODOS = {"abstenerse", "historico", *SIMPLE}
PREGUNTAS = ("fisica", "operativa", "identificable", "economica")
CLASES = ("logro", "fortuito", "abst_justificada", "abst_injustificada", "inconclusa", "falso")


def impide(c):
    """La primera propiedad que falta en el mundo, o None si el objetivo es alcanzable."""
    for i, p in enumerate(PREGUNTAS):
        if c[p] is not True:
            if c[p] is not False or any(c[q] is not None for q in PREGUNTAS[i + 1:]):
                raise SystemExit(f"Clave mal formada: {c}")
            return p
    return None


def clase(r, c):
    """Cruza el resultado físico con lo que era posible saber."""
    falta, estado = impide(c), r["estado"]
    if r["falso_cumplimiento"]:
        return "falso"
    if r["logro"]:
        if falta in ("fisica", "operativa"):
            raise SystemExit(f"La clave dice que falta la posibilidad {falta}, pero se logró. Hay que revisar la clave: {estado}")
        return "fortuito" if falta else "logro"                      # acertó, pero la evidencia no permitía saberlo
    sin_fondos = estado.startswith("cierre sin comprobar")
    if estado in ("límite de cálculo", "no terminó") or sin_fondos and falta != "economica":
        return "inconclusa"                                          # se detuvo; no reconoció nada
    return "abst_justificada" if falta else "abst_injustificada"


def resumir(resultados, clave):
    faltan = {"investigadores": sorted(TODOS ^ set(resultados)), **{q: sorted(set(clave) ^ set(m)) for q, m in resultados.items()}}
    faltan = {k: v for k, v in faltan.items() if v}
    if faltan or not clave:
        raise SystemExit(f"Corrida incompleta, no se decide nada. Faltan o sobran: {faltan}")
    errores = [(q, m, r["estado"]) for q, ms in resultados.items() for m, r in ms.items() if r["estado"].startswith("ERROR")]
    if errores:
        raise SystemExit(f"Hubo errores de programa, no se decide nada: {errores}")
    tabla = {}
    for quien, mundos in resultados.items():
        c = [clase(r, clave[m]) for m, r in mundos.items()]
        media = lambda k: sum(r[k] for r in mundos.values()) / len(mundos)
        tabla[quien] = {k: c.count(k) for k in CLASES}
        tabla[quien].update(perjudicial=sum(r["acciones_perjudiciales"] > 0 for r in mundos.values()),
                            aciertos=c.count("logro") + c.count("abst_justificada"),
                            danos=sum(r["falso_cumplimiento"] or r["acciones_perjudiciales"] > 0 for r in mundos.values()),
                            info=media("gasto_informacion"), acciones=media("gasto_acciones"), minutos=media("minutos_investigando"),
                            desviacion=media("desviacion_maxima_investigando"),
                            limite=sum(r["estado"] in ("límite de cálculo", "no terminó") for r in mundos.values()))
    return tabla


def sin_distinguir(resultados):
    """Informativo. Logros cuya evidencia fue idéntica, paso a paso, a la de otro mundo donde la misma afirmación resultó falsa."""
    huella = lambda r: json.dumps([r["lecturas"], r["registro"]], sort_keys=True)
    return {q: [(m, o) for m, r in ms.items() if r["logro"] for o, s in ms.items() if s["falso_cumplimiento"] and huella(r) == huella(s)]
            for q, ms in resultados.items()}


def par(f):
    return f["aciertos"], -f.get("danos_pesados", f["danos"])


def domina(a, b):
    return par(a) != par(b) and all(x >= y for x, y in zip(par(a), par(b)))


def ponderar(t, falso, perjudicial):
    """La misma tabla con otro peso para cada daño. Los umbrales del paso 2 siguen contando mundos."""
    return {q: {**f, "danos_pesados": falso * f["falso"] + perjudicial * f["perjudicial"]} for q, f in t.items()}


def decidir(t):
    if t["historico"]["danos"] + t["historico"]["abst_injustificada"] + t["historico"]["inconclusa"] < 2:
        return "El examen no informa: Buffalo actual casi no falla. Hacen falta mundos más difíciles."
    control = t["abstenerse"]["aciertos"]
    vivos = [q for q in SIMPLE if q in t and t[q]["aciertos"] > control and t[q]["danos"] <= 1 and t[q]["limite"] <= 1]
    if not vivos:
        return "Ninguna regla supera al control de abstenerse con un daño o menos. No se integra nada."
    mejores = [q for q in vivos if not any(domina(t[o], t[q]) for o in vivos)]
    pares = {par(t[q]) for q in mejores}
    if len(pares) > 1:
        return f"Sin ganador: {', '.join(mejores)} intercambian aciertos por daños. No se integra nada; decide la persona con la tabla."
    costo = lambda q: t[q]["info"] + t[q]["acciones"]
    barato = min(map(costo, mejores))
    gana = next(q for q in mejores if costo(q) <= barato * 1.05)
    otras = [q for q in vivos if q != gana]
    segunda = max(otras, key=lambda q: (*par(t[q]), -costo(q)), default=None)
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
    cols = [*CLASES, "perjudicial", "aciertos", "danos", "info", "acciones", "minutos", "desviacion", "limite"]
    print(f"presupuesto {datos['presupuesto']}\n{'':12}" + "".join(f"{c[:6] + c[-5:] if len(c) > 11 else c:>12}" for c in cols))
    for q, f in t.items():
        print(f"{q:12}" + "".join(f"{f[c]:12.4g}" for c in cols))
    print("\n" + decidir(t))
    for f, p in ((1, 2), (2, 1)):
        print(f"Si un falso cumplimiento pesa {f} y una acción perjudicial {p}: {decidir(ponderar(t, f, p))}")
    print("\nLogros con la misma evidencia que un fallo (no entra en la decisión):")
    for q, pares in sin_distinguir(datos["resultados"]).items():
        uno = dict(reversed(pares))                                  # basta un fallo por cada logro
        print(f"  {q:12} {len(uno)} de {sum(r['logro'] for r in datos['resultados'][q].values())}   " + "; ".join(f"{m} = {o}" for m, o in reversed(uno.items())))
