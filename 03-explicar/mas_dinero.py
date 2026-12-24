import sys,json; sys.path.insert(0, "Buffalo-E1-v0.2.1")
from calificar import *
print("más dinero:")
for m in ("W02","W03","W06","W08"):
    w=cargar("mundos_e1.py")[m](); env=Entorno(w,60); b=Explicador(env,True); fin=b.correr(); r={"registro":env.registro,"buffalo":lo_que_dice(b),"gasto_informacion":float(env.gasto_info)}
    a=analizar(m,r); print(m,fin,float(env.gasto_info),"expl",a["explicaciones"],"verdad",a["incluye la verdad"],[h["en_palabras"] for h in r["buffalo"]["explicaciones"]][:6],[x["operacion"] for x in env.registro], a["balance"],a["balance real"], a["con una más"])
print("patrón antes y después, y nada más:")
for m,x in (("W02","calibrar"),("W03","calibrar"),("W04","calibrar"),("W05","agua"),("W06","calibrar"),("W07","calibrar"),("W08","calibrar")):
    r=plan((m,(x,),(x,),"A" if m=="W07" else "B")); print(m,"expl",r[3],"hechos",r[4],"verdad",r[5],"gasto",r[6],r[7][:6])
