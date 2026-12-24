"""El linter científico de buffalo-lab, llevado al agua: sus once reglas sobre lo que el explicador DEDUCE.

    python reproducir.py usar cientifico.py 10000000 300                     el explicador de la etapa 05
    python reproducir.py usar cientifico.py 10000000 300 --programa 08       el de la 08, si está en el repositorio
    python reproducir.py usar cientifico.py 10000000 300 --json C:\\ruta\\salida.json

`linter.py` compara lo afirmado con la verdad o con la nota. Aquí se transforma el problema de una manera que no debería cambiar la conclusión (otro orden,
otros nombres, otras unidades, un dato ajeno de menos, una copia de más) o que debería cambiarla de una sola manera, y se mira qué hace el programa.
La propiedad, las precondiciones y los límites de cada regla están en REGLAS.md. Salida: 0 sin contraejemplos, 1 con alguno, 2 sin completar."""
import argparse, copy, json, re, sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from multiprocessing import Pool
import adaptador as A, explicador as X
from adaptador import AGUA, MEDIDOR, OTRO, Azar, Entorno
from compatibles import compatibles
from prototipos.nivel0.algebra import suma
from prototipos.nivel0.nucleo import ENTRA, SALE

REGLAS = {
    "ID-01": "cambiar nombres u orden no cambia lo que se concluye ni lo que se hace",
    "OBS-01": "quitar un dato ajeno no cambia lo que se calcula con los otros",
    "REF-01": "una contradicción a la vista pesa más que un dato que falta",
    "PRE-01": "todo supuesto del que depende una frase va escrito",
    "JUS-01": "la frase dice lo mismo que prueba la cuenta en que se apoya",
    "EVI-01": "una copia del mismo dato no es otra prueba",
    "ALC-01": "un dato de otro lapso no cambia lo dicho de este",
    "CUA-01": "«cuadra una» no es «no hay otra», y «suma cero» no es «no hay»",
    "VIA-01": "si dos caminos discrepan, se conserva lo que sostiene cada uno",
    "DIM-01": "cambiar de unidad, de reloj o de nivel de referencia no cambia la conclusión",
    "LIM-01": "«no me alcanzó» no se confunde con «no se puede saber»"}


# ---------- los programas, en un formato común
def frase(clase, q, a, b, v, forma, supone=()): return {"clase": clase, "pregunta": q, "desde": a, "hasta": b, "valor": v, "forma": forma, "supone": set(supone)}


class Programa:
    """crear(env) -> investigador; investigar(x); leer(x) vuelve a deducir desde lo observado y da {frases, hipotesis, escritas, texto, roto}."""
    def __init__(self, crear, redactar, frases): self.crear, self.redactar, self.frases = crear, redactar, frases

    def correr(self, mundo, bolsa=None): x = self.crear(Entorno(mundo, mundo.bolsa if bolsa is None else bolsa)); x.investigar(); return x

    def leer(self, x):
        x.rehacer(); r = x.informe(); texto = self.redactar(r); cuando = {n: float(t) for n, (_, _, t, _) in enumerate(getattr(x.i, "medidas", ()), 1)}
        limpia = lambda s: re.sub(r"la medición (\d+)", lambda g: f"la medición del minuto {cuando[int(g[1])]:g}", s)          # el número depende del orden de compra
        linea = next((l for l in texto.splitlines() if l.startswith("SUPONGO")), "").partition(": ")[2]
        return {"frases": self.frases(r), "hipotesis": {frozenset(map(limpia, h)) for h in r["hipotesis"]}, "calculadas": len(r["en palabras"]), "escritas": {limpia(p) for p in linea.split(" | ") if p}, "texto": texto, "roto": r["cambio oculto"]}


def frases_05(r):
    return [frase("AFIRMO", q, t["desde"], t["hasta"] if t["comprobado hasta"] is None else t["comprobado hasta"], v, "cada minuto") for t in r["tramos"] for q, v in t["afirma"].items()]


def frases_08(r):
    out = [frase("MEDIDO", q, l["desde"], l["hasta"], v, "promedio") for l in r["lapsos"] for q, v in l["mide"].items()]
    out += [frase("SI", q, l["desde"], l["hasta"], v, "promedio", ["nada cambió en el lapso"]) for l in r["lapsos"] for q, v in l["si"].items()]
    return out + [frase("CAMBIO", "algo cambió", a, b, None, "existe") for a, b in r["ocultos"]]


PROGRAMAS = {"05": Programa(lambda env: X.Explicador(env, "pronto"), X.redactar, frases_05)}
try:
    import explicador_b
    PROGRAMAS["08"] = Programa(explicador_b.ExplicadorB, explicador_b.redactar, frases_08)
except ImportError: pass


# ---------- transformaciones del mundo: el investigador ve lo mismo escrito de otra manera
class Visto:
    """El mundo `m` con otros nombres, orden, unidad (k), reloj y nivel de referencia. La física no cambia."""
    def __init__(self, m, nombres=None, al_reves=False, k=1, reloj=0, nivel=0):
        self.m, self.n, self.r, self.k, self.reloj, self.nivel, self.bolsa = m, nombres or {}, al_reves, F(k), reloj, nivel, m.bolsa; self.de = {v: q for q, v in self.n.items()}

    def _d(self, d, f=lambda v: v): xs = [(self.n.get(q, q), f(v)) for q, v in d.items()]; return dict(xs[::-1] if self.r else xs)
    def _l(self, xs): return [(t + self.reloj, (v + self.nivel) * self.k) for t, v in xs]
    def _nombres(self, xs): xs = [self.n.get(x, x) for x in xs]; return xs[::-1] if self.r else xs

    def presentacion(self):
        p = dict(self.m.presentacion()); por = lambda d: self._d(d, lambda v: v * self.k)
        return p | {"acumulacion": self.n.get(p["acumulacion"], p["acumulacion"]), "entradas": self._nombres(p["entradas"]), "salidas": self._nombres(p["salidas"]), "capacidad": (p["capacidad"] + self.nivel) * self.k,
                    "lecturas": self._l(p["lecturas"]), "costos": self._d(p["costos"]), "acciones": self._d(p["acciones"], lambda a: {"costo": a["costo"], "cambia": por(a["cambia"]), "fija": por(a["fija"])}),
                    "objetivo": p["objetivo"] | {c: p["objetivo"][c] * self.k for c in ("cambio_min", "cambio_max")}}

    def esperar(self, n): return self._l(self.m.esperar(n))
    def medir(self, q): q = self.de.get(q, q); return (self.m.medir(q) + (self.nivel if q == "agua" else 0)) * self.k
    def calibrar(self): e = self.m.calibrar(); return None if e is None else e * self.k
    def aplicar(self, a): self.m.aplicar(self.de.get(a, a))
    def real(self): r = self.m.real(); return {"nivel": (r["nivel"] + self.nivel) * self.k, "balance": r["balance"] * self.k}


class DosTomas(Azar):
    """El mismo sorteo con la entrada repartida en dos tomas declaradas: hace falta para que haya un orden que permutar."""
    def presentacion(self):
        p = super().presentacion(); return p | {"entradas": ["entrada", "toma"], "costos": {**p["costos"], "toma": p["costos"]["entrada"]}}
    def medir(self, q): return 2 * self.u if q == "toma" else super().medir(q) - (2 * self.u if q == "entrada" else 0)


NOMBRES = {"entrada": "zanja", "desagüe": "boca", "toma": "acequia", "agua": "embalse", "A": "M4", "B": "M3", "C": "M2", "D": "M1"}


def deshacer(l, nombres=(), k=1, reloj=0):
    """La lectura de un problema transformado, devuelta a los nombres, las unidades y el reloj de partida."""
    vuelve = lambda s: s
    for q, v in dict(nombres).items(): vuelve = (lambda f, q, v: lambda s: f(s).replace(f"«{v}»", f"«{q}»"))(vuelve, q, v)
    hora = lambda s: re.sub(r"del minuto (\S+)", lambda g: f"del minuto {float(g[1]) - reloj:g}", vuelve(s))
    return {"frases": [{**f, "desde": f["desde"] - reloj, "hasta": f["hasta"] - reloj, "valor": f["valor"] if f["valor"] is None else F(f["valor"]) / F(k)} for f in l["frases"]],
            "hipotesis": {frozenset(map(hora, h)) for h in l["hipotesis"]}, "escritas": {"; ".join(sorted(hora(p).split("; "))) for p in l["escritas"]}}


firma = lambda fs: sorted((f["clase"], f["pregunta"], float(f["desde"]), float(f["hasta"]), None if f["valor"] is None else float(f["valor"])) for f in fs)
operaciones = lambda x, de={}: sorted((float(r["minuto"]), r["operacion"].split(" ")[0], de.get(r["operacion"].partition(" ")[2], r["operacion"].partition(" ")[2])) for r in x.env.registro)


def comparar(a, b, que):
    """[(clase, ¿difiere?, detalle)] entre dos lecturas que deberían decir lo mismo."""
    out = [(f"{que}: lo que afirma", firma(a["frases"]) != firma(b["frases"]), {"antes": firma(a["frases"]), "después": firma(b["frases"])}),
           (f"{que}: las hipótesis que calcula", a["hipotesis"] != b["hipotesis"], {"solo antes": [sorted(h) for h in a["hipotesis"] - b["hipotesis"]][:2], "solo después": [sorted(h) for h in b["hipotesis"] - a["hipotesis"]][:2]})]
    if a["hipotesis"] == b["hipotesis"]: out.append((f"{que}: las hipótesis que escribe", a["escritas"] != b["escritas"], {"solo antes": sorted(a["escritas"] - b["escritas"])[:1], "solo después": sorted(b["escritas"] - a["escritas"])[:1]}))
    return out


# ---------- volver a deducir con otras observaciones, sin volver a investigar
def con(P, x, quitar=(), compras=None):
    y = copy.copy(x); y.env = copy.copy(x.env); y.env.lecturas = [l for l in x.env.lecturas if l[0] not in quitar]; y.cortes = list(x.cortes); y.compras = list(x.compras) if compras is None else compras
    return P.leer(y)


def ajenas(x):
    """Minutos de lecturas que se pueden retirar: ni la primera ni la última, ni donde se compró algo, ni donde empieza un tramo."""
    usados = {t for t, *_ in x.compras} | {t for t, _ in x.cortes}; return [t for t, _ in x.env.lecturas[1:-1] if t not in usados]


# ---------- las once reglas. Cada una: (P, semilla, clase de mundo) -> [(clase, ¿contraejemplo?, detalle)]
def id01(P, s):
    out = []
    for clase, base in ((Azar, "una entrada"), (DosTomas, "dos entradas")):
        x = P.correr(clase(s)); a = P.leer(x)
        for que, k in (("otro orden", {"al_reves": True}), ("otros nombres", {"nombres": NOMBRES}), ("otro orden y otros nombres", {"al_reves": True, "nombres": NOMBRES})):
            y = P.correr(Visto(clase(s), **k)); b = deshacer(P.leer(y), k.get("nombres", {})); de = {v: q for q, v in k.get("nombres", {}).items()}
            mismas = operaciones(x) == operaciones(y, de); out.append((f"{que}, {base}: lo que hace", not mismas, {"antes": operaciones(x), "después": operaciones(y, de)}))
            if mismas: out += comparar(deshacer(a), b, f"{que}, {base}")
        juntas = [(i, i + 1) for i in range(len(x.compras) - 1) if x.compras[i][:2] == x.compras[i + 1][:2]]
        for i, j in juntas[:2]:
            c = list(x.compras); c[i], c[j] = c[j], c[i]; out += comparar(deshacer(a), deshacer(con(P, x, compras=c)), "dos mediciones del mismo instante, al revés")
    return out


def obs01(P, s):
    x = P.correr(Azar(s)); a = P.leer(x); out = []
    for t in ajenas(x)[:4]:
        b = con(P, x, quitar={t}); mide = lambda l: [f for f in l["frases"] if f["pregunta"] in (AGUA, MEDIDOR)]
        out.append(("sin una lectura intermedia, lo medido", firma(mide(a)) != firma(mide(b)), {"sin la lectura del minuto": float(t), "antes": firma(mide(a)), "después": firma(mide(b))}))
    if any(q not in ("patrón", "agua") for _, _, q, _ in x.compras):
        b = con(P, x, compras=[c for c in x.compras if c[2] in ("patrón", "agua")]); f = lambda l: firma([y for y in l["frases"] if y["pregunta"] != OTRO])
        out.append(("sin los caudales, lo que sale de calibrar", f(a) != f(b), {"antes": f(a), "después": f(b)}))
    return out


recta = lambda ps: all((y[1] - x[1]) * (z[0] - y[0]) == (z[1] - y[1]) * (y[0] - x[0]) for x, y, z in zip(ps, ps[1:], ps[2:]))


def ref01(P, s):
    """Una frase que necesita que nada cambie no puede quedar en pie si tres datos conservados de su lapso no están en línea."""
    x = P.correr(Azar(s)); out = []
    for t in [None, *ajenas(x)[:4]]:
        l = P.leer(x) if t is None else con(P, x, quitar={t}); L = [p for p in x.env.lecturas if p[0] != t]; C = sorted({(p, v) for p, _, q, v in x.compras if q == "patrón"})
        for f in l["frases"]:
            if f["forma"] != "cada minuto" and not f["supone"]: continue
            dentro = lambda ps: [p for p in ps if f["desde"] <= p[0] <= f["hasta"]]; rota = not recta(dentro(L)) or not recta(dentro(C))
            out.append(("con todos los datos" if t is None else "con un hueco en otro minuto", rota, {"frase": firma([f])[0], "hueco": t and float(t)}))
    return out


def premisas(w, f, medidas):
    """Qué supuestos del diccionario cumple un mundo compatible, para el lapso de la frase."""
    a, b = int(f["desde"]), int(f["hasta"]); neto = lambda t: w.agua[t] - w.otro[t]; uno = lambda xs: len(set(xs)) <= 1
    return {n for n, ok in (("nada cambió en el lapso", uno(w.agua[a:b]) and uno(w.otro[a:b])), ("el flujo sin declarar no cambió en el lapso", uno(w.otro[a:b])),
                            ("los caudales medidos ya eran los del lapso", all(neto(t) == neto(u) for t in medidas for u in range(a, b)))) if ok}


def rige(x, t, o):
    """El minuto cuyo flujo ve una medición. Hecha antes de actuar en el minuto t, todavía ve el de t - 1."""
    return int(t) - 1 if o == 1 and any(c == t and n != "no hacer nada" for c, n in x.cortes) else int(t)


def caudales(x, f): return {rige(x, t, o) for t, o, q, _ in x.compras if q in x.env.entradas + x.env.salidas and f["desde"] <= t <= f["hasta"]}


def pre01(P, s):
    m = Azar(s)
    if not m.calibra: return []
    x = P.correr(m); ps = compatibles(x.env, m.u); out = []
    for f in P.leer(x)["frases"]:
        if f["pregunta"] != OTRO or f["hasta"] <= f["desde"]: continue
        medidas = caudales(x, f)
        malos = [premisas(w, f, medidas) for w in ps if w.media(OTRO, f["desde"], f["hasta"]) * m.u != f["valor"]]; todas = ("nada cambió en el lapso", "los caudales medidos ya eran los del lapso", "el flujo sin declarar no cambió en el lapso")
        pendientes = [y for y in malos if f["supone"] <= y]; falta = None
        if pendientes: falta = next((set(c) for n in range(1, 4) for c in combinations(todas, n) if not any(f["supone"] | set(c) <= y for y in pendientes)), {"ninguno del diccionario basta"})
        out.append((f"{f['clase']}: " + ("depende de algo no escrito: " + " + ".join(sorted(falta - f["supone"])) if falta else "lo escrito basta"), bool(falta), {"frase": firma([f])[0], "caudales medidos en el minuto": sorted(medidas)}))
    return out


def jus01(P, s):
    """La resta de dos calibraciones prueba un promedio. ¿La frase dice eso, o dice algo que otro mundo con las mismas calibraciones desmiente?"""
    m = Azar(s)
    if not m.calibra: return []
    x = P.correr(m); ps = compatibles(x.env, m.u); out = []; serie = lambda w, q: w.agua if q == AGUA else w.deriva
    for f in P.leer(x)["frases"]:
        a, b = int(f["desde"]), int(f["hasta"])
        if f["clase"] == "CAMBIO": mal = any(len(set(w.agua[a:b])) == 1 and len(set(w.otro[a:b])) == 1 for w in ps)
        elif f["pregunta"] == OTRO or b <= a: continue
        elif f["forma"] == "promedio": mal = any(w.media(f["pregunta"], a, b) * m.u != f["valor"] for w in ps)
        else: mal = any(v * m.u != f["valor"] for w in ps for v in serie(w, f["pregunta"])[a:b])
        out.append((f"{f['pregunta']}, dicho como «{f['forma']}»", mal, {"frase": firma([f])[0]}))
    return out


def evi01(P, s):
    x = P.correr(Azar(s)); a = P.leer(x); out = []
    for q in ("patrón", *x.env.entradas, *x.env.salidas):
        i = next((i for i, c in enumerate(x.compras) if c[2] == q), None)
        if i is None: continue
        out += comparar(deshacer(a), deshacer(con(P, x, compras=x.compras[:i + 1] + x.compras[i:])), "la calibración, dos veces" if q == "patrón" else "un caudal, dos veces")
    return out


def alc01(P, s):
    x = P.correr(Azar(s)); C = sorted({t for t, _, q, _ in x.compras if q == "patrón"}); out = []
    for f in P.leer(x)["frases"]:                             # ¿de qué minutos son los datos que la sostienen? Esta parte se escribió conociendo el error del PR 2
        if f["pregunta"] == OTRO and (m := caudales(x, f)): out.append((f"{f['clase']}: ningún caudal medido dentro del lapso, y no lo dice", not any(f["desde"] <= t < f["hasta"] for t in m), {"frase": firma([f])[0], "caudales del minuto": sorted(m)}))
    if len(C) < 3: return out
    u = Azar(s).u; ultimo = C[-1]; otra = lambda t: [(p, o, q, v + u if q == "patrón" and p == t else v) for p, o, q, v in x.compras]
    antes = lambda l: firma([f for f in l["frases"] if f["hasta"] < ultimo and f["pregunta"] in (AGUA, MEDIDOR)]); a = P.leer(x)
    if antes(a): b = con(P, x, compras=otra(ultimo)); out.append(("otra calibración posterior", antes(a) != antes(b), {"antes": antes(a), "después": antes(b), "se contradice": b["roto"]}))
    toca = lambda l: firma([f for f in l["frases"] if f["hasta"] == ultimo and f["pregunta"] == AGUA])
    if toca(a): out.append(("la calibración propia sí debe cambiarlo", toca(a) == toca(con(P, x, compras=otra(ultimo))), {"frase": toca(a)}))
    return out


def cua01(P, s):
    l = P.leer(P.correr(Azar(s))); out = []
    # una entrada y una salida ocultas e iguales dan exactamente los mismos datos que ninguna: lo probado es que SUMAN cero
    for f in l["frases"]:
        if f["pregunta"] == OTRO and f["valor"] == 0: out.append(("«no hay» cuando solo probó que suma cero", bool(re.search(r"no hay (nada|entradas ni salidas) sin declarar", l["texto"])), {"frase": firma([f])[0]}))
    if l["escritas"]: out.append(("la lista de hipótesis avisa si está cortada", l["calculadas"] > len(l["escritas"]) and not re.search(r"\by otras\b|\bmás\b.*hipótesis", l["texto"]), {"calculadas": l["calculadas"], "escritas": len(l["escritas"])}))
    return out


def via01(P, s):
    x = P.correr(Azar(s)); l = P.leer(x); i = getattr(x, "i", None); C = sorted({t for t, _, q, _ in x.compras if q == "patrón"}); out = []
    if len(C) > 1: out.append(("con una contradicción, conserva la resta de calibraciones" if l["roto"] else "sin contradicción, da la resta de calibraciones", not any(f["pregunta"] == AGUA for f in l["frases"]), {"calibró en": list(map(float, C))}))
    hip = x.informe()["hipotesis"] if i else []
    for f in l["frases"]:
        if f["pregunta"] != OTRO or not hip or f["hasta"] <= f["desde"]: continue
        a, b = f["desde"], f["hasta"]; partes = []
        for k in range(len(i.tramos)):
            p, q = max(a, i.tramos[k][0]), min(b, i._fin(k))
            if q > p: partes += [(F(q - p) / (b - a), {f"{ENTRA}·{k}": 1}), (-F(q - p) / (b - a), {f"{SALE}·{k}": 1})]
        cabe = [r for h in hip if (r := i._rango(suma(*partes), i.supuestos - h)) and (r[0] is None or r[0] <= f["valor"]) and (r[1] is None or f["valor"] <= r[1])]
        out.append(("el flujo que calcula y el que supone, sin avisar de que chocan", not cabe, {"frase": firma([f])[0], "hipótesis": sorted(l["escritas"])[:3]}))
    return out


def dim01(P, s):
    x = P.correr(Azar(s)); a = deshacer(P.leer(x)); out = []
    for que, k in (("litros a galones", {"k": F(1000000000, 3785411784)}), ("mil veces mayor", {"k": 1000}), ("el reloj empieza una hora después", {"reloj": 60}), ("el nivel se mide desde más abajo", {"nivel": 500})):
        y = P.correr(Visto(Azar(s), **k)); b = deshacer(P.leer(y), k=k.get("k", 1), reloj=k.get("reloj", 0)); ops = [(t - k.get("reloj", 0), *r) for t, *r in operaciones(y)]
        out.append((f"{que}: lo que hace", operaciones(x) != ops, None)); out += comparar(a, b, que) if operaciones(x) == ops else []
    return out


def lim01(P, s):
    m = Azar(s); l = P.leer(P.correr(m)); out = []; habla = lambda l: any(f["pregunta"] == OTRO for f in l["frases"])
    if not habla(l):
        rico = habla(P.leer(P.correr(Azar(s), 999))); motivo = re.search(r"dinero|alcanz|presupuesto|pagar", l["texto"]) if rico else re.search(r"patrón|aunque|ni con", l["texto"])
        out.append(("calla sobre el flujo por falta de dinero y no lo dice" if rico else "calla sobre el flujo aunque sobre el dinero", not motivo, {"texto": l["texto"].splitlines()[-1]}))
    if m.bolsa > 6:                                           # con menos dinero puede callar más, nunca decir lo contrario de un mismo lapso
        pobre = P.leer(P.correr(Azar(s), 6)); v = {(f["clase"], f["pregunta"], f["desde"], f["hasta"]): f["valor"] for f in l["frases"]}
        for f in pobre["frases"]:
            c = (f["clase"], f["pregunta"], f["desde"], f["hasta"])
            if c in v: out.append(("con menos dinero, el mismo lapso", v[c] != f["valor"], {"frase": firma([f])[0], "con más": None if v[c] is None else float(v[c])}))
    return out


FUNCIONES = {"ID-01": id01, "OBS-01": obs01, "REF-01": ref01, "PRE-01": pre01, "JUS-01": jus01, "EVI-01": evi01, "ALC-01": alc01, "CUA-01": cua01, "VIA-01": via01, "DIM-01": dim01, "LIM-01": lim01}


def una(xs):
    programa, s, reglas = xs; out = {}
    for r in reglas:
        try: out[r] = FUNCIONES[r](PROGRAMAS[programa], s)
        except Exception as e: out[r] = f"{type(e).__name__}: {e}"
    return s, out


def principal():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("desde", type=int); p.add_argument("cuantos", type=int)
    p.add_argument("--programa", default="05", choices=sorted(PROGRAMAS)); p.add_argument("--reglas", nargs="*", default=list(FUNCIONES)); p.add_argument("--json"); a = p.parse_args()
    with Pool() as pool: T = dict(sorted(pool.imap_unordered(una, [(a.programa, s, a.reglas) for s in range(a.desde, a.desde + a.cuantos)], chunksize=2)))
    print(f"Linter científico, programa {a.programa}, semillas {a.desde} a {a.desde + a.cuantos - 1}"); fallos = fallidos = 0; guarda = {}
    for r in a.reglas:
        casos, malos, donde = Counter(), Counter(), {}; caidas = [(s, x[r]) for s, x in T.items() if isinstance(x[r], str)]
        for s, x in T.items():
            for clase, mal, d in (x[r] if isinstance(x[r], list) else []):
                casos[clase] += 1
                if mal: malos[clase] += 1; donde.setdefault(clase, []).append((s, d))
        fallos += sum(malos.values()); fallidos += len(caidas); guarda[r] = {"casos": casos, "contraejemplos": malos, "ejemplos": {c: x[:5] for c, x in donde.items()}, "sin completar": caidas}
        print(f"\n{r}  {REGLAS[r]}: {sum(malos.values())} contraejemplos en {sum(casos.values())} casos" + (f"; {len(caidas)} mundos SIN COMPLETAR, p. ej. {caidas[0]}" if caidas else ""))
        for c in sorted(malos, key=malos.get, reverse=True): print(f"   {malos[c]:5} de {casos[c]:5}  {c}   semillas {[s for s, _ in donde[c]][:3]}")
    if a.json: json.dump(guarda, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    return 2 if fallidos else int(fallos > 0)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(principal())
