"""Segunda versión del explicador. Corrige lo que encontraron las revisiones de la etapa 05, que tenía una sola causa: daba por constante
lo que solo había visto en un instante. Ahora hay cuatro clases de frase, y cada una dice de qué minutos habla:
  MEDIDO     cuánto cambió el agua y cuánto se desvió el medidor ENTRE dos calibraciones. Es una resta: un total y su promedio, no un ritmo.
  SI…        la entrada o salida sin declarar. Solo vale si nada cambió dentro de ese lapso, y se dice. Los flujos se miden en un instante.
  SUPONGO    las explicaciones más simples, que busca el núcleo.
  NO SÉ      lo que falta."""
import sys
from explicador import Explicador
AGUA, MEDIDOR, OTRO = "cambio del agua", "deriva del medidor", "flujo sin declarar"


class ExplicadorB(Explicador):
    def __init__(self, env):
        super().__init__(env); self.accion = None                              # (minuto, nombre)
        for t in self.quiebres(): self.cortes.append((t, "no hacer nada"))      # también cuentan los cambios anteriores a actuar
        self.rehacer()

    # ---------- lo que se ve en las lecturas
    def pendientes(self):
        L = self.env.lecturas; return {a: ((y - x) / (b - a), b) for (a, x), (b, y) in zip(L, L[1:])}

    def quiebres(self):
        L = self.env.lecturas; p = self.pendientes(); return [b for (a, _), (b, _) in zip(L, L[1:]) if b in p and p[a][0] != p[b][0]]

    def pareja(self, a, b):
        """¿La lectura mantuvo la misma pendiente en todo el lapso, y hay al menos dos intervalos seguidos que lo confirmen?"""
        p = self.pendientes(); actuo = self.accion and self.accion[0]; dentro = [t for t in p if a <= t < b]; m = {p[t][0] for t in dentro}
        if actuo is not None and a < actuo < b or len(m) != 1: return False
        m = m.pop(); antes = next((t for t in p if p[t][1] == a), None)
        vecinos = [t for t, borde in ((antes, a), (b if b in p else None, b)) if t is not None and borde != actuo and p[t][0] == m]
        return len(dentro) + len(vecinos) >= 2

    # ---------- lo medido
    def patrones(self): return sorted((t, v) for t, _, q, v in self.compras if q == "patrón")

    def lapsos(self):
        h, P = dict(self.env.lecturas), self.patrones(); actuo = self.accion and self.accion[0]; out = []
        for (a, x), (b, y) in zip(P, P[1:]):
            if a == b: continue
            agua = (y - x) / (b - a); f = {"desde": a, "hasta": b, "mide": {AGUA: agua, MEDIDOR: (h[b] - h[a]) / (b - a) - agua}, "sin cambios visibles": self.pareja(a, b), "si": {}}
            for t, orden in {(t, o) for t, o, q, _ in self.compras if t in (a, b)}:
                if t == actuo and (orden == 1) == (a == actuo): continue          # medido del otro lado de la intervención
                q = {k: v for s, o, k, v in self.compras if s == t and o == orden}
                if all(k in q for k in self.sistema.flujos) and self.pareja(a, b):
                    f["si"][OTRO] = agua - sum(q[k] for k in self.env.entradas) + sum(q[k] for k in self.env.salidas)
            out.append(f)
        return out

    def ocultos(self):
        """Dos restas distintas mientras la lectura no cambió de pendiente: algo cambió y el medidor no lo mostró."""
        l = self.lapsos(); return [(p["desde"], q["hasta"]) for p, q in zip(l, l[1:]) if p["hasta"] == q["desde"] and p["mide"][AGUA] != q["mide"][AGUA] and self.pareja(p["desde"], q["hasta"])]

    # ---------- la investigación
    def flujos(self, por):
        """Los dos flujos, juntos o nada: por separado no contestan."""
        faltan = [q for q in self.sistema.flujos if not any(t == self.env.ahora and o == self.orden() and k == q for t, o, k, _ in self.compras)]
        if faltan and self.pagable(sum(self.env.costos[q] for q in faltan)):
            for q in faltan: self.comprar(q, por)

    def otra_calibracion(self, por):
        """Dos calibraciones separadas 2 minutos, las dos después del último cambio visible."""
        c, m = self.env.costo_calibrar, 2 * self.env.costo_minuto
        if not any(t == self.env.ahora for t, _ in self.patrones()):
            if not self.pagable(c): return False
            self.comprar("calibrar", por)
        if not self.pagable(c + m): return False
        cambio = self.esperar(2, por); self.comprar("calibrar", por); return not cambio

    def investigar(self):
        env = self.env
        if env.costo_calibrar is None: return self.sin_patron()
        if self.pagable(env.costo_calibrar): self.comprar("calibrar", "¿el medidor dice la verdad antes de actuar?")
        if self.compras and self.compras[-1][3] != env.habitual: self.otra_calibracion("el medidor está mal: ¿existe el problema?")
        a = next(iter(self.i.decidir(self.obj).acciones), None)
        if a and self.sistema.acciones[a].toca:
            env.aplicar(a, "la intervención que elegiría Buffalo"); self.accion = (env.ahora, a); self.cortes.append((env.ahora, a)); self.rehacer()
        fin = env.ahora + env.H
        if self.accion or not self.lapsos(): self.otra_calibracion("¿qué hizo el agua al actuar?")
        for _ in range(6):
            if self.algo_raro(): self.flujos("¿hay una entrada o salida sin declarar?")
            falta = fin - env.ahora
            if falta <= 0 or not self.esperar(falta, "¿cambia algo?"): break
            self.otra_calibracion("algo cambió: ¿qué hace ahora el agua?")
        if self.patrones() and self.patrones()[-1][0] < env.ahora and self.pagable(env.costo_calibrar): self.comprar("calibrar", "¿sigue igual?")
        if not any(f["si"] for f in self.lapsos()): self.flujos("sobra dinero: ¿hay algo sin declarar aunque nada parezca raro?")
        return self.informe()

    def informe(self):
        r = super().informe(); r["lapsos"], r["ocultos"] = self.lapsos(), self.ocultos(); r["ahora"] = self.env.ahora
        for l in r["lapsos"]:                                                  # si ya se sabe que algo cambió ahí, la condición no se cumple
            if any(a <= l["desde"] and l["hasta"] <= b for a, b in r["ocultos"]): l["si"] = {}
        if self.quiebres() and self.patrones(): r["visto después"] = [t for t in self.quiebres() if t >= self.patrones()[-1][0]]
        return r


def redactar(r):
    f = lambda x: f"{float(x):g}"; o = []
    for l in r["lapsos"]:
        a, d = l["mide"][AGUA], l["mide"][MEDIDOR]; n = l["hasta"] - l["desde"]; o.append(f"Entre el minuto {f(l['desde'])} y el {f(l['hasta'])}" + ("" if l["sin cambios visibles"] else ", un lapso en que algo pudo cambiar") + ":")
        o.append("  MEDIDO: el agua " + ("terminó igual" if a == 0 else f"{'subió' if a > 0 else 'bajó'} {f(abs(a * n))}, {f(abs(a))} por minuto en promedio"))
        o.append("  MEDIDO: el medidor " + ("no se desvió" if d == 0 else f"se desvió {float(d * n):+g}, {float(d):+g} por minuto en promedio"))
        for x in l["si"].values(): o.append("  SI nada cambió dentro de ese lapso: " + ("no hay nada sin declarar" if x == 0 else f"hay una {'entrada' if x > 0 else 'salida'} sin declarar de {f(abs(x))} por minuto"))
    for a, b in r["ocultos"]: o.append(f"MEDIDO: algo cambió entre el minuto {f(a)} y el {f(b)} sin que el medidor lo mostrara")
    if m := r["dos medidores"]:
        a, b, h, y = m; o.append(f"Entre el minuto {f(a)} y el {f(b)} los dos medidores cuentan {'lo mismo: lo creo si no fallan igual' if h == y else 'cambios distintos: sin un patrón NO SÉ cuál falla'}")
    if r["en palabras"]: o.append("SUPONGO (lo más simple que cuadra, sin comprobar): " + " | ".join(r["en palabras"][:8]))
    if r["lapsos"] and r["lapsos"][-1]["hasta"] < r["ahora"]: o.append(f"NO SÉ qué hizo el agua después del minuto {f(r['lapsos'][-1]['hasta'])}")
    if not any(l["si"] for l in r["lapsos"]): o.append("NO SÉ si hay una entrada o salida sin declarar")
    return "\n".join(o)


if __name__ == "__main__":
    from correr import cargar
    from entorno import Entorno
    ruta, *solo = sys.argv[1:]
    for m, c in cargar(ruta).items():
        if solo and m not in solo: continue
        w = c(); env = Entorno(w, w.presentacion().get("presupuesto", 15)); r = ExplicadorB(env).investigar()
        print(f"\n== {m}  gastó {r['gasto']:g} de {float(env.presupuesto):g}, {r['minutos']:g} minutos: " + ", ".join(x["operacion"] for x in env.registro)); print(redactar(r))
