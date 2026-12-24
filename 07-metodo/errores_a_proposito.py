"""¿El linter nota un error que nadie le contó? Mete errores, de uno en uno, en copias temporales del explicador, del evaluador y del sorteo.

    python reproducir.py usar errores_a_proposito.py 4000 60 salida.json          unos diez minutos
    python reproducir.py usar errores_a_proposito.py revisar                      solo comprueba que cada cambio se puede aplicar

La lista, lo que se espera de cada uno y la forma de contar se fijaron ANTES de correr. Las reglas del linter no se tocan durante la prueba.

El programa sin alterar ya da contraejemplos, así que el código de salida no sirve para distinguir. Se compara con el original en las mismas semillas:
  detectado   alguna regla señala, en neto, al menos un 5 % más de mundos (10 % en PER-01), o un contraejemplo más si la regla mira el conjunto
  se cae      el linter no termina: avisa de que algo va mal, pero no de qué
  escapa      nada de lo anterior, aunque el cambio sí altera lo que se hace, se informa o se califica
  sin efecto  en estas semillas no altera nada: no cuenta"""
import json, os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

X, E, M = "explicador.py", "evaluar.py", "mundos_azar.py"
FIRME = "return r[0] if r and r[0] is not None and r[0] == r[1] else None"
DUDOSOS = "return {s for s in i.supuestos if s != CONSTANTES and"
AFIRMA = '"afirma": {} if roto else {q: v for q, e in self.cantidades(i, k).items() if (v := self.firme(e)) is not None}})'
JUICIO = '"no afirma" if q not in afirma or real is None else "acierta" if afirma[q] == real else "FALSO"'
# clave, archivo, antes, después, qué es, qué se espera
ERRORES = [
    ("P01", X, '{f"{ENTRA}·{k}": 1, f"{SALE}·{k}": -1}}', '{f"{ENTRA}·{k}": -1, f"{SALE}·{k}": 1}}', "llama entrada a la salida oculta, y al revés", "SOS-01"),
    ("P02", X, DUDOSOS, DUDOSOS + ' "medidor" not in s and', "da por bueno el medidor y lo afirma igual", "SOS-01"),
    ("P03", X, FIRME, "return r[0] if r and r[0] is not None else None", "si solo sabe un mínimo, afirma el mínimo", "SOS-01"),
    ("P04", X, DUDOSOS, DUDOSOS + ' "quedó como se pidió" not in s and "cambió por su cuenta" not in s and', "da por hecho que los ajustes se cumplen", "SOS-01"),
    ("P05", X, '"gasto": float(env.gasto_info)}', '"gasto": 0.0}', "informa que no gastó nada", "escapa"),
    ("P06", X, "'sube' if v > 0 else 'baja'", "'sube' if v < 0 else 'baja'", "calcula bien y escribe «sube» donde baja", "escapa"),
    ("P07", X, 'if r["falta"]: o.append(', 'if False: o.append(', "no escribe lo que le faltó por saber", "escapa"),
    ("P08", X, "max([t for t in patrones if i.tramos[k][0] < t <= fines[k]], default=None)", "fines[k]", "dice haber comprobado hasta el final del tramo", "SOS-01"),
    ("P09", X, 'self.cortes.append((L[-2][0], "no hacer nada")); self.rehacer(); return True', "pass", "ve el cambio y no parte el tramo", "SOS-01"),
    ("P10", X, "return self.i._rango({}, self.i.supuestos - self.dudosos(self.i)) is None", "return False", "nunca admite que los datos se contradicen", "escapa"),
    ("P11", X, "return self.env.gasto_info + costo <= self.env.presupuesto", "return self.env.gasto_info + costo <= self.env.presupuesto + 3", "cree que tiene 3 más de dinero", "se cae"),
    ("P12", X, "return self.hipotesis() != [frozenset()]", "return len(self.hipotesis()) > 1", "si solo hay una explicación, no pregunta por el flujo oculto", "SIL-01"),
    ("P13", X, 'if ultimo is not None and ultimo < env.ahora and self.pagable(env.costo_calibrar):', "if False:", "no comprueba al final si algo cambió", "escapa"),
    ("P14", X, "return self.i.cortas()", "return self.i.cortas()[:1]", "se queda con una hipótesis y calla las otras", "escapa"),
    ("P15", X, FIRME, "return 2 * r[0] if r and r[0] is not None and r[0] == r[1] else None", "da el cambio cada dos minutos y dice «por minuto»", "SOS-01"),
    ("P16", X, AFIRMA, '"afirma": {} if roto else {q: v if v is not None else 0 for q, e in self.cantidades(i, k).items() for v in [self.firme(e)]}})', "lo que no sabe lo afirma como cero", "SOS-01"),
    ("P17", X, AFIRMA, AFIRMA[:-1].replace("if (v := self.firme(e)) is not None}", 'if (v := self.firme(e)) is not None or (k == n - 1 and (v := env._mundo.historia[-1][q]) is not None)}') + ")", "copia de la clave lo que no pudo deducir", "SOS-01"),
    ("P18", X, "next((x for x, a in self.sistema.acciones.items() if a is i.tramos[k][1]), None)", "next(iter(self.sistema.acciones))", "nombra una acción que no aplicó", "escapa"),
    ("E01", E, "if afirma[q] == real else", "if abs(afirma[q] - real) <= m.u else", "da por bueno un error de una unidad", "COB-01"),
    ("E02", E, JUICIO, JUICIO.replace('"FALSO"', '"no afirma"'), "cuenta lo falso como si hubiera callado", "escapa"),
    ("E03", E, "if afirma[q] == real else", "if abs(afirma[q]) == abs(real) else", "no mira si sube o baja", "escapa"),
    ("E04", E, JUICIO, JUICIO.replace('"no afirma" if', '("acierta" if real == 0 else "no afirma") if'), "premia callar cuando la respuesta era cero", "escapa"),
    ("E05", E, "real = media(m.historia, desde, hasta, q)", "real = media(m.historia, desde + 1, hasta, q)", "empieza a mirar un minuto tarde", "escapa"),
    ("E06", E, "real = media(m.historia, desde, hasta, q)", 'real = media(m.historia, desde, hasta, "cambio del agua")', "compara todo con la verdad del agua", "escapa"),
    ("E07", E, 'out[q] = "no afirma" if q not in afirma', 'out[q] = "no afirma" if q == PREGUNTAS[2] or q not in afirma', "nunca califica el flujo oculto", "COB-01"),
    ("E08", E, '        out = {"juicio": juzgar(m, afirma, a, b),', '        if "FALSO" in juzgar(m, afirma, a, b).values(): raise ValueError("no válido")\n        out = {"juicio": juzgar(m, afirma, a, b),', "aparta como «no válidos» los mundos donde falla", "escapa"),
    ("E09", E, "env = Entorno(m, m.bolsa); r = X.Explicador(env, espera)", "env = Entorno(m, m.bolsa + 6); r = X.Explicador(env, espera)", "le da más dinero al explicador que al otro", "SIM-01"),
    ("M01", M, 'if r.random() < .45: self.fallas["otro"]', 'if r.random() < 0: self.fallas["otro"]', "el sorteo nunca pone un flujo oculto", "RIV-01"),
    ("M02", M, 'if r.random() < .45: self.fallas["deriva"]', 'if r.random() < 0: self.fallas["deriva"]', "el medidor casi nunca deriva", "escapa"),
]
# cambios correctos: cualquier aviso es una falsa alarma
INOCUOS = [
    ("C01", X, "sorted(self.planes(), key=lambda p: (p[0], p[1]))", "sorted(self.planes(), key=lambda p: (p[0], -p[1]))", "a igual precio, prefiere esperar más", None),
    ("C02", X, "for d in range(0, int(env.H) + 1, 2)]", "for d in range(0, int(env.H) + 1, 4)]", "planea esperas de cuatro en cuatro minutos", None),
    ("C03", X, "sorted(self.planes(), key=lambda p: (p[0], p[1]))", "sorted(self.planes(), key=lambda p: (len(p[3]), p[0], p[1]))", "prefiere menos mediciones aunque cuesten más", None),
    ("C04", X, "(comprobado hasta el minuto", "(verificado hasta el minuto", "dice lo mismo con otra palabra", None),
    ("C05", X, "for _ in range(6):", "for _ in range(10):", "se permite más vueltas", None),
    ("C06", X, AFIRMA, AFIRMA.replace("{} if roto", "{} if roto or k < n - 1"), "solo afirma sobre el último tramo", None),
    ("C07", E, "return sum(xs) / len(xs) if xs else None", "return sum(xs, xs[0] * 0) / len(xs) if xs else None", "suma igual, escrito de otra forma", None),
    ("C08", E, "LIMITE = 60", "LIMITE = 90", "espera más antes de rendirse", None),
]
CONJUNTO = ("EVI-01", "RIV-01", "GEN-01")
HUELLA = '''
import json, sys
import adaptador as A
def limpio(x): return {k: str(v) for k, v in x.items() if k != "segundos"}
out = {}
for s in range(int(sys.argv[1]), int(sys.argv[1]) + int(sys.argv[2])):
    try:
        m = A.mundo(s); env, af, ex = A.explicador(m); r = ex["informe"]
        falso = sum(a["hasta"] > a["desde"] and sum(h[a["pregunta"]] for h in m.historia[int(a["desde"]):int(a["hasta"])]) / (a["hasta"] - a["desde"]) != a["valor"] for a in af)
        out[s] = [str((A.X.redactar(r), r["gasto"], sorted(map(sorted, r["hipotesis"])), env.registro, limpio(A.E.una((s, "pronto"))[2]))), falso]
    except Exception as e: out[s] = [type(e).__name__, 0]
print(json.dumps(out))
'''


def alterar(origen, cambio):
    t = Path(tempfile.mkdtemp(prefix="linter-")); shutil.copytree(origen, t, dirs_exist_ok=True)
    if cambio:
        clave, archivo, antes, despues = cambio[:4]; p = t / archivo; s = p.read_text(encoding="utf-8")
        if s.count(antes) != 1: raise SystemExit(f"{clave}: el texto aparece {s.count(antes)} veces en {archivo}")
        s = s.replace(antes, despues); compile(s, archivo, "exec"); p.write_text(s, encoding="utf-8")
    (t / "huella.py").write_text(HUELLA, encoding="utf-8"); return t


def correr(origen, cambio, desde, cuantos):
    t = alterar(origen, cambio)
    try:
        r = subprocess.run([sys.executable, "linter.py", desde, cuantos, "--imprecisos", "20", "--json", "l.json"], cwd=t, capture_output=True, text=True, encoding="utf-8")
        h = subprocess.run([sys.executable, "huella.py", desde, cuantos], cwd=t, capture_output=True, text=True, encoding="utf-8")
        l = json.loads((t / "l.json").read_text(encoding="utf-8")) if (t / "l.json").exists() else None
        return {"linter": l, "huella": json.loads(h.stdout) if h.returncode == 0 else None, "salida": r.returncode, "error": "" if l else (r.stderr.strip().splitlines() or ["?"])[-1][:200]}
    finally: shutil.rmtree(t, ignore_errors=True)


def comparar(base, r, cuantos):
    h, b = r["huella"], base["huella"]; efecto = cuantos if h is None else sum(h[s][0] != b[s][0] for s in b); falsas = None if h is None else sum(x[1] for x in h.values()) - sum(x[1] for x in b.values())
    if r["linter"] is None: return {"veredicto": "se cae", "avisos": {}, "mundos alterados": efecto, "falsas de más": falsas, "error": r["error"]}
    avisos, rastro = {}, {}
    for k, x in r["linter"].items():
        y = base["linter"][k]; n = x["contraejemplos"] - y["contraejemplos"] if k in CONJUNTO else len(x["mundos con contraejemplo"]) - len(y["mundos con contraejemplo"])
        minimo = 1 if k in CONJUNTO else 2 if k == "PER-01" else max(1, round(cuantos * .05))
        if n >= minimo: avisos[k] = n
        elif n > 0: rastro[k] = n
        if x["sin completar"] > y["sin completar"]: rastro[k + " sin completar"] = x["sin completar"] - y["sin completar"]
    return {"veredicto": "detectado" if avisos else "escapa" if efecto else "sin efecto", "avisos": avisos, "rastro": rastro, "mundos alterados": efecto, "falsas de más": falsas}


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    aqui = os.getcwd(); todos = ERRORES + INOCUOS
    if sys.argv[1:] == ["revisar"]:
        for c in todos: shutil.rmtree(alterar(aqui, c))
        print(f"{len(ERRORES)} errores y {len(INOCUOS)} cambios inocuos se aplican"); sys.exit()
    desde, cuantos, destino = sys.argv[1:4]; t0 = time.time(); base = correr(aqui, None, desde, cuantos); n = int(cuantos); out = {}
    with ThreadPoolExecutor(2) as p:
        for c, r in zip(todos, p.map(lambda c: correr(aqui, c, desde, cuantos), todos)):
            v = out[c[0]] = {"qué es": c[4], "se esperaba": c[5], **comparar(base, r, n)}
            print(f"{c[0]}  {v['veredicto']:11}{'esperado: ' + c[5] if c[5] else 'inocuo':20} altera {v['mundos alterados']:3} mundos, falsas {v['falsas de más'] if v['falsas de más'] is not None else '?':>4}  {v['avisos'] or ''} {'rastro ' + str(v['rastro']) if v.get('rastro') else ''} {v.get('error', '')}  {c[4]}", flush=True)
    json.dump({"semillas": [int(desde), n], "casos": out}, open(destino, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"{time.time() - t0:.0f} s", file=sys.stderr)
