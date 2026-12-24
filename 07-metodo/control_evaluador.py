"""Un evaluador de control para probar el linter. NO sustituye a `evaluar.py` ni es una propuesta de corrección.

Califica todos los tramos, cada minuto y el aviso de cambio oculto, con la misma regla para los dos programas. No califica las hipótesis,
a propósito: el linter debe callar en lo demás y señalar justo eso."""
import explicador as X
import explicar as V
from entorno import Entorno
from evaluar import PREGUNTAS
from mundos_azar import Azar


def tramos_de(i, ahora):
    """Lo que se deduce dudando de todo, leído del estado de la investigación y no del informe."""
    n, duda = len(i.tramos), X.Explicador.dudosos(i); fines = [i.tramos[k + 1][0] for k in range(n - 1)] + [ahora]; roto = i._rango({}, i.supuestos - duda) is None; out = []
    for k in range(n):
        a, z = i.tramos[k][0], fines[k]; hasta = max((t for _, t, _ in getattr(i, "patrones", ()) if a < t <= z), default=z); dice = {}
        for q, e in X.Explicador.cantidades(None, i, k).items():
            r = None if roto else i._rango(e, i.supuestos - duda)
            if r and r[0] is not None and r[0] == r[1]: dice[q] = r[0]
        out.append((a, hasta, dice))
    return out, roto


def una(t):
    s, quien = t; m = Azar(s); env = Entorno(m, m.bolsa)
    if quien == "anterior": b = V.Explicador(env, True); b.correr(); tramos, roto = tramos_de(b.i, env.ahora)
    else:
        r = X.Explicador(env, quien).investigar(); roto = r["cambio oculto"]
        tramos = [(x["desde"], x["hasta"] if x["comprobado hasta"] is None else x["comprobado hasta"], x["afirma"]) for x in r["tramos"]]
    def nota(a, b, dice, q): return "no afirma" if q not in dice else "acierta" if b > a and all(h[q] == dice[q] for h in m.historia[int(a):int(b)]) else "FALSO"
    juicio = {q: nota(*tramos[-1], q) for q in PREGUNTAS}
    juicio |= {f"{q}, tramo {k}": nota(*x, q) for k, x in enumerate(tramos[:-1]) for q in PREGUNTAS}
    return s, quien, {"juicio": {**juicio, "cambio oculto": "lo anuncia" if roto else "no lo anuncia"}}
