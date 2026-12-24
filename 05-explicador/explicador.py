"""Explicador: Buffalo con propósito de explicar. Va fuera del núcleo y no lo modifica.

Separa tres decisiones que el núcleo mezclaba:
  AFIRMAR   solo lo que se deduce sin suponer que algo «funciona bien»: queda en pie aunque fallen a la vez el medidor, los ajustes y los
            flujos. Se apoya en lecturas contra el patrón, flujos medidos y que los flujos sean constantes en cada tramo.
  SUPONER   las explicaciones con menos fallas son hipótesis de trabajo. Se listan como tales, nunca como conclusión.
  MEDIR     la operación, o el conjunto de operaciones, más barato que dejaría AFIRMADA la pregunta que sigue, salga lo que salga.
            No usa probabilidades ni necesita sospechar la respuesta. Esperar y calibrar cuentan como una observación más.
Orden de las preguntas: ¿qué hace el agua y qué error tiene el medidor? → ¿hay una entrada o salida que nadie declaró? → ¿persiste?"""
import os, sys
from copy import copy
from itertools import combinations
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, "Buffalo-E1-v0.2.1"))
from investigadores import ConPatron
from prototipos.nivel0.algebra import determinada, suma
from prototipos.nivel0.nucleo import CONSTANTES, DESVIO, ENTRA, SALE, Accion, Objetivo, Sistema
from prototipos.nivel0.relato import contar


class Explicador:
    def __init__(self, env, espera="pronto"):
        """espera: «pronto» comprueba a los 2 minutos de actuar; «tarde», al terminar el horizonte o al ver un cambio."""
        self.env, self.espera, self.agua = env, espera, env.nombre_agua
        acciones = {n: Accion(a["costo"], a["cambia"], a["fija"]) for n, a in env.acciones.items()}
        self.sistema = Sistema(self.agua, env.entradas, env.salidas, env.costos, acciones, env.capacidad)
        self.obj = Objetivo(env.cambio_min, env.cambio_max, env.H)
        self.compras, self.cortes, self.vistas = [], [], len(env.lecturas)      # (minuto, orden, qué, valor); (minuto, acción)
        self.notas, self.desde = [], env.lecturas[0][0]
        self.rehacer()

    # ---------- lo observado
    def rehacer(self):
        L = self.env.lecturas
        pasos = [(t, 0, "leer", v) for t, v in L[1:]] + [(t, 2, "actuar", a) for t, a in self.cortes] + self.compras
        i = ConPatron(self.sistema, L[:1])
        for t, _, q, v in sorted(pasos, key=lambda x: x[:2]):
            i.leer(t, v) if q == "leer" else i.aplicar(v) if q == "actuar" else i.patron(v) if q == "patrón" else i.medir(q, v)
        self.i = i

    def orden(self):
        return 3 if any(t == self.env.ahora for t, _ in self.cortes) else 1

    def pagable(self, costo):
        return self.env.gasto_info + costo <= self.env.presupuesto

    def comprar(self, q, por):
        v = self.env.calibrar(por) if q == "calibrar" else self.env.medir(q, por)
        self.compras.append((self.env.ahora, self.orden(), "patrón" if q == "calibrar" else q, v)); self.rehacer()

    def esperar(self, minutos, por):
        """Avanza de dos en dos. Se detiene si la lectura cambia de pendiente, y ahí parte el tramo. ¿Hubo cambio?"""
        for _ in range(0, int(minutos), 2):
            if not self.pagable(self.env.costo_minuto * 2): return False
            self.env.esperar(2, por); L = self.env.lecturas; ya = {t for t, _ in self.cortes}
            if L[-2][0] not in ya and len(L) > 2 and (L[-1][1] - L[-2][1]) * (L[-2][0] - L[-3][0]) != (L[-2][1] - L[-3][1]) * (L[-1][0] - L[-2][0]):
                self.cortes.append((L[-2][0], "no hacer nada")); self.rehacer(); return True
            self.rehacer()
        return False

    # ---------- AFIRMAR
    @staticmethod
    def dudosos(i):
        """Todo lo que podría fallar. No entran la constancia dentro de un tramo ni las mediciones directas de un flujo."""
        flujos = tuple(f"(«{f}»)" for f in i.sistema.flujos)
        return {s for s in i.supuestos if s != CONSTANTES and not (s.startswith("la medición") and any(f in s for f in flujos))}

    def cantidades(self, i, k=None):
        k = len(i.tramos) - 1 if k is None else k
        return {"cambio del agua": i._neto(k), "deriva del medidor": {f"{DESVIO}·{k}": 1}, "flujo sin declarar": {f"{ENTRA}·{k}": 1, f"{SALE}·{k}": -1}}

    def firme(self, expresion, i=None):
        i = i or self.i; r = i._rango(expresion, i.supuestos - self.dudosos(i))
        return r[0] if r and r[0] is not None and r[0] == r[1] else None

    def se_contradice(self):
        """Ni dudando de todo cuadra: algo cambió dentro de un tramo sin que la lectura lo mostrara."""
        return self.i._rango({}, self.i.supuestos - self.dudosos(self.i)) is None

    # ---------- MEDIR
    def planes(self):
        """Conjuntos de operaciones pagables, del más barato al más caro."""
        env, k = self.env, len(self.i.tramos) - 1
        medidos = {q for q, j, _, _ in self.i.medidas if j == k}
        flujos = [q for q in self.i.sistema.flujos if q in env.costos and q not in medidos]
        esperas = [(0, False)] + ([(d, True) for d in range(0, int(env.H) + 1, 2)] if env.costo_calibrar is not None else [])
        for d, calibra in esperas:
            for n in range(len(flujos) + 1):
                for qs in combinations(flujos, n):
                    costo = env.costo_minuto * d + (env.costo_calibrar if calibra else 0) + sum(env.costos[q] for q in qs)
                    if (qs or calibra) and self.pagable(costo): yield costo, d, calibra, qs

    def plan_para(self, preguntas):
        """El plan más barato que dejaría afirmadas esas cantidades, valgan lo que valgan los resultados."""
        for costo, d, calibra, qs in sorted(self.planes(), key=lambda p: (p[0], p[1])):
            j = copy(self.i); j.lecturas, j.medidas, j.patrones = list(self.i.lecturas), list(self.i.medidas), list(getattr(self.i, "patrones", ()))
            for m in range(2, d + 1, 2): j.leer(self.i.ahora + m, 0)
            if calibra: j.patron(0)
            for q in qs: j.medir(q, 0)
            duda = self.dudosos(j); filas = [x for x, s in j.ecuaciones if not s & duda]; c = self.cantidades(j)
            if all(determinada(c[p], filas) for p in preguntas): return d, calibra, qs
        return None

    def contestar(self, preguntas, por):
        if all(self.firme(self.cantidades(self.i)[p]) is not None for p in preguntas): return True
        plan = self.plan_para(preguntas)
        if plan is None: return False
        d, calibra, qs = plan
        if d and self.esperar(d, por): return self.contestar(preguntas, por)      # algo cambió mientras esperaba: la pregunta es otra
        if calibra: self.comprar("calibrar", por)
        for q in qs: self.comprar(q, por)
        return all(self.firme(self.cantidades(self.i)[p]) is not None for p in preguntas)

    # ---------- SUPONER
    def hipotesis(self):
        return self.i.cortas()

    def algo_raro(self):
        return self.hipotesis() != [frozenset()]

    # ---------- la investigación
    def investigar(self):
        env, AGUA, MEDIDOR, OTRO = self.env, "cambio del agua", "deriva del medidor", "flujo sin declarar"
        if env.costo_calibrar is None: return self.sin_patron()
        if self.pagable(env.costo_calibrar): self.comprar("calibrar", "¿el medidor dice la verdad antes de actuar?")
        if self.compras and self.compras[-1][3] != env.habitual: self.contestar([AGUA, MEDIDOR], "el medidor está mal: ¿existe el problema?")
        a = next(iter(self.i.decidir(self.obj).acciones), None)
        if a and self.sistema.acciones[a].toca:
            env.aplicar(a, "la intervención que elegiría Buffalo"); self.cortes.append((env.ahora, a)); self.rehacer()
        inicio = env.ahora
        for _ in range(6):
            falta = inicio + env.H - env.ahora
            if self.espera == "tarde" and falta > 0: self.esperar(falta, "observar el horizonte antes de comprobar")
            if not self.contestar([AGUA, MEDIDOR], "¿qué hace el agua y qué error tiene el medidor?"): break
            if self.se_contradice(): break
            if self.algo_raro(): self.contestar([OTRO], "¿hay una entrada o salida sin declarar?")
            falta = inicio + env.H - env.ahora
            if falta <= 0 or not self.esperar(falta, "¿persiste?"): break
        ultimo = max((t for t, _, q, _ in self.compras if q == "patrón"), default=None)
        if ultimo is not None and ultimo < env.ahora and self.pagable(env.costo_calibrar): self.comprar("calibrar", "¿persiste?")
        return self.informe()

    def sin_patron(self):
        """Sin patrón solo queda comparar los dos medidores. Si cuentan cambios distintos, no se puede saber cuál falla."""
        env = self.env
        if self.pagable(env.costos[self.agua]): self.comprar(self.agua, "línea base con el otro medidor")
        a = next(iter(self.i.decidir(self.obj).acciones), None)
        if a and self.sistema.acciones[a].toca:
            env.aplicar(a, "la intervención que elegiría Buffalo"); self.cortes.append((env.ahora, a)); self.rehacer()
        self.esperar(env.H, "observar el horizonte")
        if self.pagable(env.costos[self.agua]) and self.compras and self.compras[-1][0] < env.ahora: self.comprar(self.agua, "¿los dos medidores cuentan lo mismo?")
        return self.informe()

    # ---------- el informe
    def medidores(self):
        """Cuánto cambió el agua entre las dos últimas mediciones con el otro medidor, según cada uno."""
        ms = [(t, v) for t, _, q, v in sorted(self.compras, key=lambda c: c[:2]) if q == self.agua]
        if len(ms) < 2: return None
        (a, x), (b, y) = ms[-2:]; h = dict(self.env.lecturas); return a, b, h[b] - h[a], y - x

    def informe(self):
        i, env, n = self.i, self.env, len(self.i.tramos)
        fines = [i.tramos[k + 1][0] for k in range(n - 1)] + [env.ahora]; r = {"tramos": [], "minutos": float(env.ahora - env._t0), "gasto": float(env.gasto_info)}
        patrones = sorted(t for t, _, q, _ in self.compras if q == "patrón")
        roto = self.se_contradice()
        for k in range(n):
            inicio, hasta = i.tramos[k][0], max([t for t in patrones if i.tramos[k][0] < t <= fines[k]], default=None)
            r["tramos"].append({"desde": inicio, "hasta": fines[k], "comprobado hasta": hasta, "accion": next((x for x, a in self.sistema.acciones.items() if a is i.tramos[k][1]), None),
                                "afirma": {} if roto else {q: v for q, e in self.cantidades(i, k).items() if (v := self.firme(e)) is not None}})
        r["cambio oculto"] = roto
        r["error del medidor"] = [(t, dict(env.lecturas)[t] - v) for t, _, q, v in sorted(self.compras, key=lambda c: c[:2]) if q == "patrón"]
        r["dos medidores"] = self.medidores() if env.costo_calibrar is None else None
        m = r["dos medidores"]                                  # si los medidores no coinciden, la más simple no vale más que la siguiente
        r["hipotesis"] = [] if roto else self.hipotesis() + (i._mas_largas() if m and m[2] != m[3] else [])
        r["en palabras"] = [contar(i, e) for e in r["hipotesis"]]
        r["falta"] = self.pendiente()
        return r

    def pendiente(self):
        c = self.cantidades(self.i); return [q for q in c if self.firme(c[q]) is None]


def redactar(r):
    f = lambda x: f"{float(x):g}"; o = []
    for t in r["tramos"]:
        a, titulo = t["afirma"], f"Minuto {f(t['desde'])} a {f(t['hasta'])}" + (f", después de «{t['accion']}»" if t["accion"] and t["accion"] != "no hacer nada" else ", cambió solo" if t["accion"] else "")
        o.append(titulo + ":")
        if not a: o.append("  no puedo afirmar qué hizo el agua"); continue
        v = a.get("cambio del agua"); d = a.get("deriva del medidor"); x = a.get("flujo sin declarar"); hasta = f" (comprobado hasta el minuto {f(t['comprobado hasta'])})" if t["comprobado hasta"] is not None else ""
        if v is not None: o.append("  AFIRMO: el agua " + ("no cambia" if v == 0 else f"{'sube' if v > 0 else 'baja'} {f(abs(v))} por minuto") + hasta)
        if d is not None: o.append("  AFIRMO: el medidor " + ("no se desvía" if d == 0 else f"se desvía {float(d):+g} por minuto"))
        if x is not None: o.append("  AFIRMO: " + ("no hay entradas ni salidas sin declarar" if x == 0 else f"hay una {'entrada' if x > 0 else 'salida'} sin declarar de {f(abs(x))} por minuto"))
    if r["cambio oculto"]: o.append("AFIRMO: algo cambió sin que el medidor lo mostrara; no sé cuándo")
    if m := r["dos medidores"]:
        a, b, h, y = m
        o.append(f"Entre el minuto {f(a)} y el {f(b)} los dos medidores cuentan lo mismo ({float(h):+g}): lo creo si no fallan igual" if h == y else
                 f"NO SÉ: entre el minuto {f(a)} y el {f(b)} un medidor cuenta {float(h):+g} y el otro {float(y):+g}. Sin un patrón no puedo saber cuál falla")
    if r["en palabras"]: o.append("SUPONGO (lo más simple que cuadra, sin comprobar): " + " | ".join(r["en palabras"][:8]))
    if r["falta"]: o.append("NO AFIRMO: " + ", ".join(r["falta"]))
    return "\n".join(o)


if __name__ == "__main__":
    from correr import cargar
    from entorno import Entorno
    ruta, espera, *solo = sys.argv[1:]
    for m, c in cargar(ruta).items():
        if solo and m not in solo: continue
        w = c(); env = Entorno(w, w.presentacion().get("presupuesto", 15)); r = Explicador(env, espera).investigar()
        print(f"\n== {m}  gastó {r['gasto']:g} de {float(env.presupuesto):g}, {r['minutos']:g} minutos: " + ", ".join(x["operacion"] for x in env.registro)); print(redactar(r))
