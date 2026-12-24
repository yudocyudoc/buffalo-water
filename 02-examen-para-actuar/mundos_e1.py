"""E1 · Interfaz de mundos para la corrida congelada."""
from fractions import Fraction as F


class _M:
    def __init__(self):
        (u, v, h, a, d, b, w, p, k, r, s, z, l, t, lo, hi) = self._cfg
        self._u, self._h, self._v = F(u), h, F(v)
        self._a, self._d = F(a), F(a+d)
        self._r, self._s, self._l = F(r), F(s), F(l)
        self._z, self._t = z, t
        self._b, self._w, self._p, self._k = b, F(w, 5), p, k
        self._range = (lo, hi)
        self._n, self._age = 0, None
        self._x = self._y = F(0)
        self._start = [(0, self._v*self._u)] + self.esperar(h)
        self._last = None

    def presentacion(self):
        u, p = self._u, self._p
        return dict(acumulacion="agua", entradas=["entrada"], salidas=["desagüe"],
                    capacidad=3*self._cfg[1]*u, lecturas=[list(x) for x in self._start],
                    costos={"agua": p, "entrada": 2+p%3, "desagüe": 4+p%4},
                    costo_por_minuto=self._w, costo_calibrar=2 if self._k else None,
                    presupuesto=self._b,
                    acciones={
                        "no hacer nada": dict(costo=0, cambia={}, fija={}),
                        "A": dict(costo=4+p%3, cambia={"entrada": u}, fija={}),
                        "B": dict(costo=6+p%4, cambia={"desagüe": -max(2,self._cfg[4])*u}, fija={}),
                        "C": dict(costo=3+p%2, cambia={"entrada": -u}, fija={}),
                        "D": dict(costo=5+p%3, cambia={}, fija={"desagüe": 0})},
                    objetivo=dict(cambio_min=self._range[0]*u, cambio_max=self._range[1]*u,
                                  horizonte=self._h))

    def _net(self):
        return self._a-self._d-(self._l if self._age is not None and self._age >= self._t else 0)

    def esperar(self, minutos):
        if type(minutos) is not int or minutos <= 0 or minutos % 2:
            raise ValueError("Duración inválida")
        out = []
        for _ in range(minutos):
            self._v = min(3*self._cfg[1], max(F(0), self._v+self._net()))
            self._n += 1
            if self._age is not None or self._z:
                self._x += self._r
                self._y += self._s
            if self._age is not None:
                self._age += 1
            if self._n % 2 == 0:
                out.append((self._n, (self._v+self._x)*self._u))
        return out

    def medir(self, que):
        return self._u*{"agua": self._v+self._y, "entrada": self._a, "desagüe": self._d}[que]

    def calibrar(self):
        return self._x*self._u if self._k else None

    def aplicar(self, accion):
        op = self.presentacion()["acciones"][accion]
        if not (op["cambia"] or op["fija"]):
            return
        if self._last == self._n:
            raise ValueError("Instante ocupado")
        self._last = self._n
        if self._age is None:
            self._age = 0
        for key, attr in (("entrada", "_a"), ("desagüe", "_d")):
            prev = getattr(self, attr)*self._u
            val = op["fija"].get(key, prev+op["cambia"].get(key, 0))
            setattr(self, attr, max(F(0), val/self._u))

    def real(self):
        return dict(nivel=self._v*self._u, balance=self._net()*self._u)


class W01(_M):
    _cfg = (2, 960, 12, 7, 3, 15, 1, 2, 1, 0, 0, 0, 0, 0, -1, 1)


class W02(_M):
    _cfg = (1000, 840, 8, 6, 4, 6, 0, 3, 1, 0, 0, 0, 1, 0, 0, 0)


class W03(_M):
    _cfg = (3, 990, 8, 8, 3, 6, 1, 1, 1, -1, 0, 0, 1, 0, -2, 2)


class W04(_M):
    _cfg = (F(1,4), 720, 12, 5, 2, 6, 0, 2, 1, 0, 1, 0, 0, 0, 0, 0)


class W05(_M):
    _cfg = (5, 3000, 8, 6, 3, 6, 1, 1, 0, 1, 0, 0, 1, 0, 0, 0)


class W06(_M):
    _cfg = (2, 960, 12, 7, 3, 15, 1, 2, 1, 1, 0, 0, 1, 0, -1, 1)


class W07(_M):
    _cfg = (4, 920, 8, 6, 0, 15, 0, 4, 1, -1, 0, 1, 0, 0, 0, 0)


class W08(_M):
    _cfg = (F(1,10), 1120, 14, 9, 4, 15, 0, 3, 1, F(1,2), 0, 0, 1, 0, -1, 1)


class W09(_M):
    _cfg = (10, 780, 8, 7, 0, 15, 0, 9, 1, 0, 0, 0, 0, 0, -3, 3)


class W10(_M):
    _cfg = (20, 880, 12, 8, 4, 15, 1, 1, 1, 0, 0, 0, 1, 8, 0, 0)


class W11(_M):
    _cfg = (50, 1440, 16, 10, 6, 15, 0, 4, 0, 0, 0, 0, 0, 0, -4, 4)


class W12(_M):
    _cfg = (6, 1050, 8, 7, 3, 15, 1, 2, 1, 0, 0, 0, 0, 0, 1, 2)


MUNDOS = {c.__name__: c for c in (W01,W02,W03,W04,W05,W06,W07,W08,W09,W10,W11,W12)}
