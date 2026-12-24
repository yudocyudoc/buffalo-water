import sys; sys.path[:0]=[".","Buffalo-E1-v0.2.1"]
import a_mano as A
from a_mano import *
# 1) ¿cuándo pierde la verdadera? Estado de W08 justo después de esperar, antes de gastar más
w=cargar("mundos_e1.py")["W08"](); env=Entorno(w,15); b=Mano(env); b.medir_("calibrar"); b.medir_("entrada"); env.aplicar("B"); b.i.aplicar("B"); b.acc.append((env.ahora,"B")); b.esperar(env.H)
es,_=todas(b.i); T=[s for s in b.i.supuestos if "otra salida" in s and "tramo 2" in s and "por su cuenta" not in s]+[]
fuga=[s for s in b.i.supuestos if s=="«otra salida» sigue igual (tramo 2)"]; der=[s for s in b.i.supuestos if s=="«desvío del medidor» sigue igual (tramo 2)"]; print(fuga,der)
for nombre,c in (("solo fuga",fuga),("solo deriva",der),("fuga + deriva (la real)",fuga+der)):
    c=frozenset(c); print(nombre,"compatible:",not b.i._imposible(b.i.supuestos-c),"| está entre las mínimas:",c in es,"| balance",[None if x is None else float(x) for x in b.i._rango(b.i._neto(1),b.i.supuestos-c)])
# 2) enmienda, ya vista la falla: no repetir en el mismo tramo una medición de flujo
viejo=A.opciones
def nuevo(env,i,es):
    ya={q for q,k,_,_ in i.medidas if k==len(i.tramos)-1}; return [o for o in viejo(env,i,es) if o[2] not in ya]
A.opciones=nuevo
for m in sys.argv[1:]: A.aplicar(m)
