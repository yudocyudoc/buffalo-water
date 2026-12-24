import sys; sys.path[:0]=[".","Buffalo-E1-v0.2.1"]
import a_mano as A
from a_mano import *
viejo=A.opciones
def nuevo(env,i,es):
    k=len(i.tramos)-1; bal=[i._rango(i._neto(k),i.supuestos-e) for e in es]; ya={q for q,kk,_,_ in i.medidas if kk==k}; out=[]
    for x,c,q,d in viejo(env,i,es):
        if q in ya: continue
        ex=i._nivel(i.ahora+d,k)[0] if q=="calibrar" else {f"{q}·{k}":1}
        rs=[i._rango(ex,i.supuestos-e) for e in es]
        s=sum(separa(rs[a],rs[b]) and separa(bal[a],bal[b]) for a in range(len(es)) for b in range(a))
        out.append((s/float(c),x,c,q,d))
    out.sort(key=lambda o:(-o[0],-o[1]/float(o[2]),o[4])); return [(x,c,q,d) for _,x,c,q,d in out]
A.opciones=nuevo
for m in sys.argv[1:]: A.aplicar(m)
