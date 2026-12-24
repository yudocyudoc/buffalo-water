"""Repite las pruebas y las compara con los resultados guardados. Python 3.11 o posterior, sin instalar nada.

    python reproducir.py                   lo rápido, unos minutos
    python reproducir.py todo              todo, cerca de una hora
    python reproducir.py 05                una etapa completa
    python reproducir.py usar explicador.py mundos_e1.py pronto W06        un programa cualquiera, con las rutas ya puestas

Cada prueba corre en una carpeta temporal con una copia de los archivos: nada de este repositorio cambia."""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
E2, R = "02-examen-para-actuar", "resultados"


def taller():
    """Una carpeta con todos los programas juntos, como cuando se escribieron."""
    t = Path(tempfile.mkdtemp(prefix="buffalo-water-"))
    for etapa in sorted(RAIZ.glob("[0-9]*-*")):
        for p in etapa.glob("*.py"): shutil.copy(p, t)
    for datos in (f"{E2}/clave_e1.json", f"03-explicar/{R}/explicaciones.json", f"05-explicador/{R}/desarrollo.json"): shutil.copy(RAIZ / datos, t)
    shutil.copytree(RAIZ / E2 / "paquete", t / "Buffalo-E1-v0.2.1"); return t


def entorno():
    rutas = [str(RAIZ), str(RAIZ / "herramientas" / "windows"), os.environ.get("PYTHONPATH", "")]
    return {**os.environ, "BUFFALO_LAB": str(RAIZ), "PYTHONPATH": os.pathsep.join(filter(None, rutas)), "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}


def ejecutar(t, orden, donde="."):
    r = subprocess.run([sys.executable, *orden], cwd=t / donde, env=entorno(), capture_output=True, text=True, encoding="utf-8")
    if r.returncode: raise RuntimeError((r.stderr or r.stdout)[-1500:])
    return r.stdout


def sin_tiempos(x):
    """Los segundos de cálculo dependen de la máquina: no se comparan."""
    if isinstance(x, dict): return {k: sin_tiempos(v) for k, v in x.items() if k != "segundos"}
    return [sin_tiempos(v) for v in x] if isinstance(x, list) else x


def texto(orden, guardado, donde="."):
    return lambda t: ejecutar(t, orden, donde).split() == (RAIZ / guardado).read_text(encoding="utf-8").split()


def datos(orden, sale, guardado, donde=".", partes=None, con_limite=False):
    def comparar(t):
        (t / donde / sale).unlink(missing_ok=True)                    # que no se compare una copia vieja
        ejecutar(t, orden, donde); leer = lambda p: sin_tiempos(json.loads(Path(p).read_text(encoding="utf-8")))
        a, b = leer(t / donde / sale), leer(RAIZ / guardado)
        if con_limite: partes_ = [k for k in b if "error" not in a[k] and "error" not in b[k]]; return set(a) == set(b) and all(a[k] == b[k] for k in partes_)      # las que topan con el límite dependen de la máquina
        return all(a[k] == b[k] for k in partes) if partes else a == b
    return comparar


def pasan(orden, donde="."):
    return lambda t: ejecutar(t, orden, donde) is not None


def pruebas_del_nucleo(t):
    return ejecutar(RAIZ, ["-m", "unittest", *(f"tests.{p.stem}" for p in sorted((RAIZ / "tests").glob("test_nivel0*.py")))]) is not None


P, S = "Buffalo-E1-v0.2.1", f"{E2}/paquete/salidas"
PRUEBAS = [     # etapa, qué se comprueba, ¿rápida?, cómo
    ("nucleo", "las pruebas del núcleo", False, pruebas_del_nucleo),
    ("01", "la sonda: ocho mundos, cuatro modos", False, datos(["investigar_solo.py", "sonda.json"], "sonda.json", f"01-sonda/{R}/resultados_sonda.json", con_limite=True)),
    ("02", "los mundos gemelos no se distinguen en 37,448 secuencias", True, texto(["gemelos.py"], f"{S}/gemelos.txt", P)),
    ("02", "la pérdida por nivel y por tiempo sí se distinguen", True, texto(["mecanismos.py"], f"{S}/mecanismos.txt", P)),
    ("02", "las tablas de los mundos conocidos", True, lambda t: all(texto(["comparar.py", f"salidas/conocidos_{b}.json"], f"{S}/tabla_{b}.txt", P)(t) for b in (15, 6))),
    ("02", "la tabla oficial del examen", True, texto(["comparar.py", str(RAIZ / E2 / R / "examen.json"), str(RAIZ / E2 / "clave_e1.json")], f"{E2}/{R}/tabla_examen.txt", P)),
    ("02", "las pruebas de la auditoría", True, pasan(["-m", "unittest", "pruebas.Auditoria021", "pruebas.Seleccion"], P)),
    ("02", "el examen completo: 72 corridas", False, datos(["correr.py", "../mundos_e1.py", "examen.json"], "examen.json", f"{E2}/{R}/examen.json", P)),
    ("02", "las 33 pruebas del paquete", False, pasan(["-m", "unittest", "pruebas"], P)),
    ("02", "los catorce mundos conocidos con $15", False, datos(["correr.py", "mundos_conocidos.py", "c.json", "--presupuesto", "15"], "c.json", f"{S}/conocidos_15.json", P)),
    ("02", "comprobar antes de actuar", True, texto(["comprobar_antes.py"], f"{E2}/{R}/comprobar_antes.txt")),
    ("03", "lo que Buffalo explica en los doce mundos", True, datos(["explicar.py"], "explicaciones.json", f"03-explicar/{R}/explicaciones.json")),
    ("03", "la comparación con la realidad", True, datos(["calificar.py"], "calificacion.json", f"03-explicar/{R}/calificacion.json")),
    ("03", "W06 con más dinero queda seguro de algo falso", True, texto(["mas_dinero.py"], f"03-explicar/{R}/mas_dinero.txt")),
    ("04", "las reglas fijadas de antemano", True, texto(["a_mano.py", "W03", "W08", "W10", "W06"], f"04-principios-a-mano/{R}/a_mano.txt")),
    ("04", "sin repetir mediciones", True, texto(["a_mano_no_repetir.py", "W08", "W02"], f"04-principios-a-mano/{R}/a_mano_no_repetir.txt")),
    ("04", "primero el agua", True, texto(["a_mano_primero_el_agua.py", "W02", "W03", "W06", "W07", "W08", "W10"], f"04-principios-a-mano/{R}/a_mano_primero_el_agua.txt")),
    ("04", "el plan de 2 minutos", True, texto(["plan_conjunto.py"], f"04-principios-a-mano/{R}/plan_conjunto.txt")),
    ("05", "los doce mundos en palabras", True, texto(["explicador.py", "mundos_e1.py", "pronto"], f"05-explicador/{R}/doce_mundos.txt")),
    ("05", "300 mundos sorteados, el explicador", True, datos(["evaluar.py", "1000", "300", "r.json", "pronto", "tarde"], "r.json", f"05-explicador/{R}/examen.json", partes=("pronto", "tarde"))),
    ("05", "300 mundos sorteados, el Buffalo anterior", False, datos(["evaluar.py", "1000", "300", "r.json", "anterior"], "r.json", f"05-explicador/{R}/examen.json", partes=("anterior",))),
    ("05", "los intentos de romper al evaluador", True, texto(["romper.py"], f"05-explicador/{R}/romper.txt")),
    ("08", "los cinco casos que rompían la primera versión", True, texto(["casos_b.py"], f"08-afirmar-lo-medido/{R}/casos.txt")),
    ("08", "todas las frases, en los mundos del examen", True, texto(["evaluar_b.py", "1000", "300", "s.json"], f"08-afirmar-lo-medido/{R}/semillas_1000_a_1299.txt")),
    ("08", "todas las frases, en 6,000 mundos nuevos", False, texto(["evaluar_b.py", "300000", "6000", "s.json"], f"08-afirmar-lo-medido/{R}/semillas_300000_a_305999.txt")),
]


def principal(que="rapido", *resto):
    if que == "usar":
        t = taller()
        try: return subprocess.run([sys.executable, *resto], cwd=t, env=entorno()).returncode
        finally: shutil.rmtree(t, ignore_errors=True)
    elegidas = [p for p in PRUEBAS if que == "todo" or p[0] == que or que == "rapido" and p[2]]
    if not elegidas: raise SystemExit(__doc__)
    mal = 0
    for etapa, nombre, _, comprobar in elegidas:
        t, inicio = taller(), time.time()
        try: dice = "igual" if comprobar(t) else "DISTINTO"
        except Exception as e: dice = f"ERROR {type(e).__name__}: {e}"
        finally: shutil.rmtree(t, ignore_errors=True)
        mal += dice != "igual"; print(f"{etapa:7}{nombre:60}{dice}   {time.time() - inicio:.0f} s", flush=True)
    print(f"\n{len(elegidas) - mal} de {len(elegidas)} salieron igual que lo guardado"); return int(mal > 0)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(principal(*sys.argv[1:]))
