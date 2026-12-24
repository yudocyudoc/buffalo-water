"""Separar causas que hoy se ven igual. Ensayo de viabilidad.

Un recipiente pierde agua, o su medidor se mueve, o las dos cosas. En operación normal TODAS las causas dan las mismas lecturas.
Solo se distinguen por cómo responden cuando se cambia algo:

    fuga        crece con el nivel              desagüe   sale más de lo que marca, en proporción al desagüe
    toma fija   no depende de nada              entrada   llega menos de lo que marca, en proporción a la entrada
    medidor +/- el agua no se mueve: se mueve la lectura

El método: guardar todas las causas (una o dos a la vez) con los tamaños que aún caben; borrar las que contradicen una lectura;
elegir la prueba que más causas separa por peso gastado; parar si queda una, si ninguna prueba separa o si se acaba el dinero."""
import itertools, random
import numpy as np

NIVEL, FLUJO, MIN, MAX = 2000., 8., .5, 4.
CAUSAS = ["fuga", "toma fija", "desagüe", "entrada", "medidor +", "medidor -"]
MODOS = [()] + [(c,) for c in CAUSAS] + [m for m in itertools.combinations(CAUSAS, 2) if m != ("medidor +", "medidor -")]
PRUEBAS = [(e, d, n, t, k) for e in (4., 8., 12.) for d in (4., 8., 12.) for n in (1000., 2000., 3000.) for t in (10, 20) for k in (True, False)]


def agua(c, e, d, n):                      # cuánta agua quita la causa por minuto, por unidad de tamaño
    return {"fuga": n / NIVEL, "toma fija": 1., "desagüe": d / FLUJO, "entrada": e / FLUJO}.get(c, 0.)
def lectura(c, e, d, n):                   # cuánto mueve la lectura
    return {"medidor +": 1., "medidor -": -1.}.get(c, -agua(c, e, d, n))
def holgura(t): return 2. + MAX * t * (15 + MAX * t) / NIVEL        # dos lecturas con error de hasta 1, y el nivel conocido a medias


class Mundo:
    """`fallas`: {causa: tamaño}. `raro`: algo que NO está en la lista de causas."""
    def __init__(self, fallas, raro=None, semilla=0, bloqueado=(), dinero=40.):
        self.fallas, self.raro, self.r, self.bloqueado, self.dinero = fallas, raro, random.Random(semilla), set(bloqueado), dinero
        self.t, self.antes, self.gasto = 0, (FLUJO, FLUJO, NIVEL), 0.
    def pierde(self, e, d, h):
        s = sum(x * agua(c, e, d, h) for c, x in self.fallas.items())
        if self.raro:
            q, x = self.raro
            s += {"agujero en la pared": x * (h > 1500), "a ratos": 2 * x * (self.t // 15 % 2), "va creciendo": x * (.5 + self.t / 60), "cuadrado del nivel": x * (h / NIVEL) ** 2}[q]
        return s
    def costo(self, p):
        e, d, n, t, k = p; return .1 * t + 4 * k + 3 * (e != self.antes[0]) + 3 * (d != self.antes[1]) + 5 * (n != self.antes[2])
    def se_puede(self, p):
        b = self.bloqueado
        return not ("entrada" in b and p[0] != FLUJO or "desagüe" in b and p[1] != FLUJO or "nivel" in b and p[2] != NIVEL or "calibrar" in b and p[4]) and self.costo(p) <= self.dinero - self.gasto + 1e-9
    def correr(self, e, d, n, t):          # cambio verdadero del agua y movimiento propio del medidor
        h = h0 = n; m = 0.
        for _ in range(t):
            h += e - d - self.pierde(e, d, h); m += self.fallas.get("medidor +", 0) - self.fallas.get("medidor -", 0); self.t += 1
        return h - h0, m
    def probar(self, p):
        self.gasto += self.costo(p); e, d, n, t, k = p; self.antes = (e, d, n); w = lambda: self.r.uniform(-1, 1)
        a, m = self.correr(e, d, n + self.r.uniform(-15, 15), t)
        return (a + w() - w() if k else None), a + m + w() - w()


def cortar(pol, a, tope):                  # polígono (o segmento, o punto) ∩ {a·x <= tope}
    out = []; g = [float(np.dot(a, v)) - tope for v in pol]
    if len(pol) == 1: return pol if g[0] <= 1e-9 else []
    for i, v in enumerate(pol):
        j = (i + 1) % len(pol)
        if g[i] <= 1e-9: out.append(v)
        if (g[i] > 1e-9) != (g[j] > 1e-9): s = g[i] / (g[i] - g[j]); out.append(v + s * (pol[j] - v))
    return out


class Buscador:
    def __init__(self):
        self.vivos = {m: [np.zeros(0)] if not m else [np.array([MIN]), np.array([MAX])] if len(m) == 1 else [np.array(v) for v in ((MIN, MIN), (MAX, MIN), (MAX, MAX), (MIN, MAX))] for m in MODOS}
        self.hechas = []
    @staticmethod
    def pendientes(m, p):
        e, d, n, t, _ = p; n = n + (e - d) * t / 2
        return np.array([-t * agua(c, e, d, n) for c in m]), np.array([t * lectura(c, e, d, n) for c in m])
    def anotar(self, p, obs):
        self.hechas.append(p); base, h = (p[0] - p[1]) * p[3], holgura(p[3])
        for m in list(self.vivos):
            pol = self.vivos[m]
            for a, y in zip(self.pendientes(m, p), obs):
                if y is None: continue
                if not m: pol = pol if abs(y - base) <= h else []
                else: pol = cortar(pol, a, y - base + h) if pol else []; pol = cortar(pol, -a, h - y + base) if pol else []
                if not pol: break
            if pol: self.vivos[m] = pol
            else: del self.vivos[m]
    def separa(self, p):                   # fracción de parejas de causas que esta prueba separa
        h = holgura(p[3]); r = []
        for m, pol in self.vivos.items():
            a, b = self.pendientes(m, p); r.append([f(float(np.dot(x, v)) for v in pol) for x in ((a, b) if p[4] else (b,)) for f in (min, max)])
        r = np.array(r); n = len(r); lo, hi = r[:, ::2], r[:, 1::2]
        aparte = ((lo[:, None] > hi[None] + 2 * h) | (hi[:, None] < lo[None] - 2 * h)).any(2)         # seguro
        c = (lo + hi) / 2; borra = ((c[:, None] > hi[None] + h) | (c[:, None] < lo[None] - h)).any(2)  # en el caso típico
        return (aparte.sum() + borra.sum()) / max(1, n * (n - 1)) / 2
    def predecir(self, e, d, n, t):
        x = [(e - d) * t + float(np.dot(self.pendientes(m, (e, d, n, t, True))[0], v)) for m, pol in self.vivos.items() for v in pol]
        return (min(x), max(x)) if x else None


GUION = [(8., 8., 2000., 20), (12., 8., 2000., 20), (8., 12., 2000., 20), (8., 8., 3000., 20)]

def investigar(mundo, como="activo", comprobar=0, semilla=0):
    """como: 'activo' elige lo que más separa; 'azar' prueba al azar; 'guion' mueve una cosa a la vez; 'mirar' no toca nada, solo calibra y resta."""
    b, r = Buscador(), random.Random(semilla); extra = comprobar; k = "calibrar" not in mundo.bloqueado
    b.anotar(GUION[0] + (k,), mundo.probar(GUION[0] + (k,)))
    guion = [p + (k,) for p in GUION[1:]]
    while b.vivos:
        op = [p for p in PRUEBAS if mundo.se_puede(p)]
        if como == "mirar": op = [p for p in op if p[:3] == (FLUJO, FLUJO, NIVEL)]
        if not op: break
        if len(b.vivos) == 1:
            nuevas = [p for p in op if p[4] == k]
            if not extra or not nuevas: break
            extra -= 1; lejos = lambda p: min(abs(p[0] - q[0]) / 4 + abs(p[1] - q[1]) / 4 + abs(p[2] - q[2]) / 1000 for q in b.hechas)
            p = max(nuevas, key=lambda p: (lejos(p), p[3], -mundo.costo(p)))
        elif como == "guion":
            guion = [p for p in guion if mundo.se_puede(p)]
            if not guion: break
            p = guion.pop(0)
        elif como == "azar": p = r.choice(op)
        else:
            s, _, p = max((b.separa(p) / mundo.costo(p), -i, p) for i, p in enumerate(op))
            if s <= 0: break
        b.anotar(p, mundo.probar(p))
    return b
