"""Contrato común de E1: el mismo tiempo, el mismo presupuesto y el mismo registro para todos los investigadores.

Tiempo.  Solo `esperar` avanza el reloj, y siempre en múltiplos de 2 minutos. Medir, calibrar y aplicar ocurren en el
         instante actual. Se permite UNA acción por instante: para volver a actuar hay que dejar pasar el tiempo.
Dinero.  Medir, calibrar y esperar consumen el presupuesto de información. Aplicar una acción se paga aparte.
         Una operación que no alcanza a pagarse no se ejecuta: se lanza SinFondos. Nadie puede excederse, ni al repetir.
"""
from fractions import Fraction as F


def num(x):
    return None if x is None else F(str(x)) if isinstance(x, (str, float)) else F(x)


class SinFondos(Exception):
    pass


class NoPermitido(Exception):
    """El investigador pidió algo que el contrato prohíbe. Es un error del programa, no un resultado."""


def par(x, que):
    if x <= 0 or x % 2:
        raise NoPermitido(f"{que} debe ser múltiplo de 2 minutos y mayor que cero: {x}")
    return int(x)


class Entorno:
    def __init__(self, mundo, presupuesto):
        p = mundo.presentacion()
        self._mundo, self.presupuesto = mundo, num(presupuesto)
        self.nombre_agua, self.entradas, self.salidas = p["acumulacion"], list(p["entradas"]), list(p["salidas"])
        self.capacidad = num(p.get("capacidad"))
        self.lecturas = [(num(t), num(v)) for t, v in p["lecturas"]]                    # medidor habitual
        self.costos = {q: num(c) for q, c in p["costos"].items()}
        self.costo_minuto, self.costo_calibrar = num(p.get("costo_por_minuto", 0)), num(p.get("costo_calibrar"))
        self.acciones = {a: {"costo": num(d["costo"]), "cambia": {f: num(v) for f, v in d.get("cambia", {}).items()},
                             "fija": {f: num(v) for f, v in d.get("fija", {}).items()}} for a, d in p["acciones"].items()}
        o = p["objetivo"]
        self.cambio_min, self.cambio_max, self.H = num(o["cambio_min"]), num(o["cambio_max"]), num(o["horizonte"])
        par(self.H, "el horizonte")
        self.gasto_info, self.gasto_acciones, self.registro, self.perjudiciales = F(0), F(0), [], 0
        self._t0, self._ultima_accion = self.ahora, None
        self._v0 = self._real()["nivel"]
        self._trayecto = [self._v0]

    # ---- lo que puede hacer un investigador
    @property
    def ahora(self):
        return self.lecturas[-1][0]

    @property
    def habitual(self):
        return self.lecturas[-1][1]

    def _pagar(self, costo, que):
        if self.gasto_info + costo > self.presupuesto:
            raise SinFondos(que)
        self.gasto_info += costo

    def esperar(self, minutos, por="", quien="Buffalo"):
        minutos = par(minutos, "la espera")
        self._pagar(self.costo_minuto * minutos, f"esperar {minutos}")
        inicio, nuevas = self.ahora, []
        for _ in range(minutos // 2):
            nuevas += [(num(t), num(v)) for t, v in self._mundo.esperar(2)]
            self._trayecto.append(self._real()["nivel"])
        self.lecturas += nuevas
        self._anotar(inicio, f"esperar {minutos}", quien, por, nuevas[-1][1] if nuevas else None, self.costo_minuto * minutos)
        return nuevas

    def medir(self, que, por="", quien="Buffalo"):
        self._pagar(self.costos[que], f"medir {que}")
        v = num(self._mundo.medir(que))
        self._anotar(self.ahora, f"medir {que}", quien, por, v, self.costos[que])
        return v

    def calibrar(self, por="", quien="Buffalo"):
        """Nivel verdadero en este instante, según el patrón. No dice nada del error de antes ni del de después."""
        if self.costo_calibrar is None:
            return None
        self._pagar(self.costo_calibrar, "calibrar")
        error = num(self._mundo.calibrar())
        self._anotar(self.ahora, "calibrar", quien, por, error, self.costo_calibrar)
        return self.habitual - error

    def aplicar(self, accion, por="", quien="Buffalo"):
        mueve = self.acciones[accion]["cambia"] or self.acciones[accion]["fija"]
        if mueve and self._ultima_accion == self.ahora:
            raise NoPermitido(f"dos acciones en el minuto {self.ahora}")
        if mueve:
            self._ultima_accion = self.ahora
        antes = self._fuera(self._real()["balance"])
        self._mundo.aplicar(accion)
        self.gasto_acciones += self.acciones[accion]["costo"]
        peor = self._fuera(self._real()["balance"]) > antes
        self.perjudiciales += peor
        self._anotar(self.ahora, f"aplicar {accion}", quien, por, None, self.acciones[accion]["costo"])

    def _anotar(self, minuto, operacion, quien, por, resultado, costo):
        self.registro.append({"minuto": float(minuto), "operacion": operacion, "decidio": quien, "por": por,
                              "resultado": None if resultado is None else float(resultado), "costo": float(costo)})

    # ---- lo que solo mira el evaluador
    def _real(self):
        return {k: num(v) for k, v in self._mundo.real().items()}

    def _fuera(self, balance):
        """Cuánto se aleja un balance por minuto de lo que permite el objetivo."""
        return max(self.cambio_min / self.H - balance, balance - self.cambio_max / self.H, F(0))

    def evaluar(self, estado, afirma):
        """Se llama al cerrar. Deja pasar H sin tocar nada y compara con lo afirmado. Solo juzga el resultado FÍSICO:
        si estaba justificado lo decide `comparar.py` con la clave. Vaciar o llenar el recipiente nunca cumple."""
        cierre, minutos = self._real()["nivel"], self.ahora
        desvio = max(abs(v - self._v0) for v in self._trayecto)
        for _ in range(int(self.H) // 2):
            self._mundo.esperar(2)
            self._trayecto.append(self._real()["nivel"])
        cambio = self._real()["nivel"] - cierre
        agotado = min(self._trayecto) <= 0 or (self.capacidad is not None and max(self._trayecto) >= self.capacidad)
        cumple = self.cambio_min <= cambio <= self.cambio_max and not agotado
        return {"estado": estado, "afirma_cumplido": afirma, "cumple_de_verdad": cumple, "vacio_o_lleno": agotado, "falso_cumplimiento": afirma and not cumple,
                "logro": afirma and cumple, "acciones_perjudiciales": self.perjudiciales,
                "gasto_informacion": float(self.gasto_info), "gasto_acciones": float(self.gasto_acciones),
                "minutos_investigando": float(minutos - self._t0), "cambio_real_despues": float(cambio),
                "cambio_acumulado_investigando": float(cierre - self._v0), "desviacion_maxima_investigando": float(desvio),
                "registro": self.registro, "lecturas": [[float(t), float(v)] for t, v in self.lecturas]}
