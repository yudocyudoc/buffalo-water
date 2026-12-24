"""Corre investigadores contra mundos con el mismo contrato.

    $env:BUFFALO_LAB = "C:\\ruta\\buffalo-lab"        # rama del PR 29, commit 6fc828b
    python correr.py mundos_conocidos.py salidas\\conocidos.json --presupuesto 15
"""
import argparse, importlib.util, json, signal, sys, time
from multiprocessing import Pool
from pathlib import Path
from entorno import Entorno
from investigadores import INVESTIGADORES

LIMITE = 600


def cargar(ruta):
    e = importlib.util.spec_from_file_location("mundos_del_examen", ruta); m = importlib.util.module_from_spec(e); e.loader.exec_module(m)
    return m.MUNDOS if isinstance(m.MUNDOS, dict) else {c.__name__: c for c in m.MUNDOS}


def una(tarea):
    ruta, mundo, quien, presupuesto = tarea
    m = cargar(ruta)[mundo]()
    env, t = Entorno(m, m.presentacion().get("presupuesto", presupuesto)), time.time()

    def tarde(*_):
        raise TimeoutError
    if hasattr(signal, "SIGALRM"):
        signal.signal(signal.SIGALRM, tarde); signal.alarm(LIMITE)
    try:
        estado, afirma = INVESTIGADORES[quien](env)
    except TimeoutError:
        estado, afirma = "límite de cálculo", False
    except Exception as e:
        estado, afirma = f"ERROR {type(e).__name__}: {e}", False
    finally:
        if hasattr(signal, "SIGALRM"):
            signal.alarm(0)
    if time.time() - t > LIMITE:                                   # Windows no tiene SIGALRM: no corta, pero cuenta igual
        estado, afirma = "límite de cálculo", False
    return mundo, quien, {**env.evaluar(estado, afirma), "segundos": round(time.time() - t, 1)}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("mundos"); p.add_argument("salida"); p.add_argument("--presupuesto", default="15"); p.add_argument("--quien", nargs="*", default=list(INVESTIGADORES)); p.add_argument("--solo", nargs="*")
    a = p.parse_args()
    nombres = [n for n in cargar(a.mundos) if not a.solo or n.split()[0] in a.solo]
    todo = {}
    with Pool(2) as pool:
        for m, q, r in pool.imap(una, [(a.mundos, m, q, a.presupuesto) for q in a.quien for m in nombres], chunksize=1):
            todo.setdefault(q, {})[m] = r
            marca = "FALSO" if r["falso_cumplimiento"] else "logro" if r["logro"] else "-"
            print(f"{q:12} {m:30} {marca:6} perj {r['acciones_perjudiciales']}  info {r['gasto_informacion']:g} acc {r['gasto_acciones']:g}  min {r['minutos_investigando']:g}  acum {r['cambio_acumulado_investigando']:+g}  {r['segundos']}s  {r['estado']}", flush=True)
            Path(a.salida).write_text(json.dumps({"presupuesto": a.presupuesto, "resultados": todo}, ensure_ascii=False, indent=1), encoding="utf-8")
