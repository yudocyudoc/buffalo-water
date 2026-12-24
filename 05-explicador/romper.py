import sys; sys.path.insert(0,'.')
import json; from collections import Counter
import evaluar as E
from evaluar import *
d=json.load(open('desarrollo.json'))["pronto"]
print("ocultos",[(s,r["fallas"]) for s,r in d.items() if r["oculto"]])
print("sin afirmar agua pudiendo calibrar",[(s,r["bolsa"],r["fallas"],r["oculto"]) for s,r in d.items() if r["calibra"] and "cambio del agua" not in r["afirma"]])
# ¿el juez detecta mentiras? 1) falsear la afirmacion 2) quitarle la calibracion verdadera al mundo
mal=0;n=0
for s in range(60):
    m=Azar(s); a,x,y,h,_,env,r=nuevo(m,"pronto")
    if "cambio del agua" in a:
        n+=1; a={**a,"cambio del agua":a["cambio del agua"]+m.u}; mal+=juzgar(m,a,x,y)["cambio del agua"]=="FALSO"
print("afirmaciones alteradas detectadas",mal,"de",n)
c=Counter()
for s in range(200):
    m=Azar(s)
    if not m.calibra: continue
    of=m.calibrar; m.calibrar=lambda of=of,m=m: of()+m.t*m.u           # un patrón que también deriva
    a,x,y,h,_,env,r=nuevo(m,"pronto"); c[juzgar(m,a,x,y)["cambio del agua"]]+=1
print("con patrón defectuoso",c)
# al final, ¿el agua sigue haciendo lo que afirma? (persistencia más allá de lo comprobado)
c=Counter()
for s in range(200):
    m=Azar(s); a,x,y,h,_,env,r=nuevo(m,"pronto")
    if "cambio del agua" in a: m.esperar(m.H); c[media(m.historia,env.ahora,env.ahora+m.H,"cambio del agua")==a["cambio del agua"]]+=1
print("sigue igual en el horizonte siguiente",c)
# ¿la hipótesis más simple contiene la verdad?
c=Counter()
for s in range(200):
    m=Azar(s)
    if not m.calibra: continue
    a,x,y,hip,_,env,r=nuevo(m,"pronto"); e=None
    i=[None]
    X_=X.Explicador.__init__
for modo in ("pronto","tarde"):
    c=Counter()
    for s in range(200):
        m=Azar(s)
        if not m.calibra: continue
        env=Entorno(m,m.bolsa); b=X.Explicador(env,modo); r=b.investigar(); i=b.i; k=len(i.tramos)-1
        if r["cambio oculto"]: c["oculto"]+=1; continue
        ult=m.historia[-1]; dentro=lambda v,q: q is not None and (q[0] is None or q[0]<=v) and (q[1] is None or v<=q[1])
        ok=any(dentro(ult["flujo sin declarar"],i._rango({f"{X.ENTRA}·{k}":1,f"{X.SALE}·{k}":-1},i.supuestos-e)) and dentro(ult["deriva del medidor"],i._rango({f"{X.DESVIO}·{k}":1},i.supuestos-e)) and all(dentro(ult[q],i._rango({f"{q}·{k}":1},i.supuestos-e)) for q in ("entrada","desagüe")) for e in r["hipotesis"])
        c["verdad entre las más simples" if ok else "NO está"]+=1
    print(modo,c)
