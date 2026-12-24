"""De los mundos con causas de la lista donde no queda una sola: ¿había una palanca bloqueada? ¿qué causas quedan juntas?"""
from collections import Counter
import causas as C, evaluar_causas as E
for blo in ("nada", "entrada", "desagüe", "nivel", "calibrar"):
    t = uno = 0; j = Counter()
    for s in range(100000, 102000):
        f, q, b = E.sortear(s)
        if (b[0] if b else "nada") != blo: continue
        w = C.Mundo(f, q, s, b, 100.); v = C.investigar(w).vivos; t += 1; uno += len(v) == 1
        if len(v) > 1: j[" / ".join("+".join(m) or "nada" for m in sorted(v, key=lambda m: (len(m), m))[:4])] += 1
    print(f"bloqueado: {blo:9} {t:5} mundos, resuelve {uno / t * 100:5.1f}%   lo que más se confunde: {j.most_common(2)}")
