"""¿Qué averigua Buffalo cuando su propósito es explicar? Los doce mundos del examen, con el mismo presupuesto y contrato.

    nucleo    El nivel 0 tal cual: obedece lo que pide cierre()["explicar"]. No sabe esperar para comprobar ni calibrar.
    explorar  El Buffalo de «resultados posibles» de E1, con una sola diferencia: en vez de «¿cambiaría la acción?» pregunta
              «¿cambiaría la explicación?». Todo lo que compra se lo entrega al núcleo.
Los dos hacen la intervención que elegiría Buffalo y después solo investigan. No se modifica ni el núcleo ni el paquete congelado.
Todo lo que sale en "buffalo" lo escribe el núcleo. La comparación con la realidad va aparte, en calificar.py."""
import json, signal, sys, time
from copy import copy
from multiprocessing import Pool
sys.path.insert(0, "Buffalo-E1-v0.2.1")
import investigadores as e1
from correr import cargar
from entorno import Entorno, SinFondos
from prototipos.nivel0.cierre import cierre
from prototipos.nivel0.correr import legible
from prototipos.nivel0.nucleo import DESVIO, ENTRA, SALE
from prototipos.nivel0.relato import contar
LIMITE = 900


class Explicador(e1.Buffalo):
    def __init__(self, env, explorar):
        super().__init__(env, explorar, explorar)
        self.intervino, self.explorar = False, explorar

    def desacuerdo(self, v):
        self.dudoso = True
        self.i.medir(self.env.nombre_agua, v)                   # el dato que no coincide también cuenta
        if self.env.costo_calibrar is not None:
            return self.patron("los medidores no coinciden")
        antes = v - self.env.habitual
        self.esperar(self.env.H, "ver si el desacuerdo crece")
        w = self.env.medir(self.env.nombre_agua, "ver si el desacuerdo crece")
        self.i.medir(self.env.nombre_agua, w)
        if w - self.env.habitual != antes:
            raise e1.Desacuerdo
        self.dudoso = False; self.frescas.add(self.env.nombre_agua)

    def puede_desmentir(self, q):
        antes = set(self.i.explicaciones())
        patron = q == self.env.nombre_agua and self.dudoso and self.env.costo_calibrar is not None
        for v in self.candidatos(q):
            j = copy(self.i); j.medidas = list(self.i.medidas)
            j.patron(v) if patron else j.medir(q, v)
            if set(j.explicaciones()) != antes:
                return True
        return False

    def intervenir(self, a, por):
        self.env.aplicar(a, por); self.i.aplicar(a); self.novedad, self.intervino = self.env.ahora, True
        self.esperar(6, "leer tras actuar")

    def correr(self):
        try:
            return self._correr()
        except SinFondos as falta: return f"se acabó el dinero: no alcanza para {falta}"
        except e1.Desacuerdo: return "medidores en desacuerdo"

    def _correr(self):
        env, i = self.env, self.i
        for _ in range(40):
            c = cierre(i, self.obj)
            if "insuficiencia estructural" in c["explicar"]["razones"]: return "falta una pieza"
            if p := c["explicar"]["pendiente"]:
                if "medir" in p: self.medir(min(p["medir"], key=env.costos.get), "separa explicaciones"); continue
                if env.gasto_acciones > 40: return "demasiadas pruebas"
                self.intervenir(p["probar"][0], "probar para separar explicaciones"); continue
            if not self.intervino:
                if q := c["actuar"]["pendiente"]: self.medir(min(q["medir"], key=env.costos.get), "falta para decidir"); continue
                a = next(iter(i.decidir(self.obj).acciones), None)
                if a and i.sistema.acciones[a].toca: self.intervenir(a, "la intervención que elegiría"); continue
                self.intervino = True
            if not self.explorar: return "cerró: " + "; ".join(c["explicar"]["razones"])
            if env.ahora - self.novedad < env.H:
                self.esperar(env.H - (env.ahora - self.novedad), "observar un horizonte"); continue
            q = next((q for q in sorted(env.costos, key=self.precio) if q not in self.frescas and self.puede_desmentir(q)), None)
            if not q: return "cerró: ningún dato pendiente cambiaría la explicación"
            self.medir(q, "podría cambiar la explicación")
        return "no terminó"


def lo_que_dice(b):
    i = b.i; n = len(i.tramos); c = cierre(i, b.obj)["explicar"]
    piezas = [ENTRA, SALE, DESVIO, *i.sistema.flujos]
    def historia(e):
        return {"en_palabras": contar(i, e), "retira": sorted(e), "error fijo": i._rango({"error fijo": 1}, i.supuestos - e),
                **{q: [i._rango({f"{q}·{k}": 1}, i.supuestos - e) for k in range(n)] for q in piezas}}
    r = {"explicaciones": [historia(e) for e in i.explicaciones()], "tramos": [t for t, _ in i.tramos],
         "agua ahora": i.vale(i.sistema.acumulacion), "balance ahora": i.vale("balance"),
         "con una falla más": [contar(i, a) for a in i.alternativas()][:12], "cuántas con una falla más": len(i.alternativas()),
         "coincidencias": [contar(i, e) for e in i.coincidencias()][:6], "cierre": c}
    if n > 1:
        r["efectos"] = [{"accion": next(x for x, a in i.sistema.acciones.items() if a is accion), "directo": i.efecto(tramo=k), "total": i.efecto(total=True, tramo=k)}
                        for k, (_, accion) in enumerate(i.tramos[1:], 2)]
        r["cambio físico del balance"], r["cambio que marca el medidor"] = i.cambio_fisico(), i.cambio_registrado()
        r["probar"] = sorted(i.que_probar())
    return legible(r)


def una(tarea):
    m, modo = tarea
    w = cargar("mundos_e1.py")[m](); env = Entorno(w, w.presentacion()["presupuesto"]); b = Explicador(env, modo == "explorar"); t = time.time()
    def tarde(*_): raise TimeoutError
    signal.signal(signal.SIGALRM, tarde); signal.alarm(LIMITE); fin = dicho = None
    try:
        fin = b.correr(); dicho = lo_que_dice(b)
    except TimeoutError: fin = (fin or "") + " límite de cálculo"
    except Exception as e: fin = f"ERROR {type(e).__name__}: {e}"
    signal.alarm(0)
    return m, modo, {"fin": fin, "buffalo": dicho, "gasto_informacion": float(env.gasto_info), "gasto_acciones": float(env.gasto_acciones), "minutos": float(env.ahora - env._t0),
                     "registro": env.registro, "lecturas": [[float(a), float(v)] for a, v in env.lecturas], "segundos": round(time.time() - t, 1)}


if __name__ == "__main__":
    todo = {}
    with Pool(2) as p:
        for m, modo, r in p.imap_unordered(una, [(m, x) for x in ("nucleo", "explorar") for m in cargar("mundos_e1.py")]):
            todo.setdefault(modo, {})[m] = r
            print(f"\n{modo} {m}  {r['fin']}  info {r['gasto_informacion']:g} acc {r['gasto_acciones']:g} min {r['minutos']:g} {r['segundos']}s", flush=True)
            print("   ", " | ".join(f"{x['operacion']}={x['resultado']}" for x in r["registro"]))
            for h in (r["buffalo"] or {}).get("explicaciones", []): print("    ·", h["en_palabras"])
            json.dump(todo, open("explicaciones.json", "w"), ensure_ascii=False, indent=1)
