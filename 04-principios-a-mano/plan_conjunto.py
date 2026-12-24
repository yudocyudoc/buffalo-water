"""Alternativa de GPT: calibrar, actuar, esperar d, recalibrar y medir los dos flujos. Y cómo elegir d y el conjunto sin saber la respuesta."""
import sys; sys.path[:0]=[".","Buffalo-E1-v0.2.1"]
from a_mano import *
from itertools import combinations
def prefijo(m,d,presupuesto=None):
    w=cargar("mundos_e1.py")[m](); env=Entorno(w,presupuesto or w.presentacion()["presupuesto"]); b=Mano(env); b.medir_("calibrar"); env.aplicar("B"); b.i.aplicar("B"); b.acc.append((env.ahora,"B")); b.esperar(d); print("   esperar",d,"lectura",float(env.habitual)); b.medir_("calibrar"); return w,env,b
def resumen(b,env,w):
    es,_=todas(b.i); k=len(b.i.tramos)-1; n=min(map(len,es)); cortas=[e for e in es if len(e)==n]
    print(f"   {len(es)} explicaciones; las {len(cortas)} de {n} falla(s):",[contar(b.i,e) for e in cortas]); print("   balance",{tuple(None if x is None else float(x) for x in b.i._rango(b.i._neto(k),b.i.supuestos-e)) for e in es},"real",float(env._real()["balance"]),"gasto",float(env.gasto_info)); return es
def juntas(b,env,es):
    """¿Cuánto separa cada medición sola y cuánto las dos, según las explicaciones en pie? (el núcleo ya sabe comparar conjuntos)"""
    for plan in (("entrada",),("desagüe",),("entrada","desagüe")):
        s=sum(b.i._distingue(plan,a,c) for a,c in combinations(es,2)); print("     ",plan,f"${float(sum(env.costos[q] for q in plan)):g}","separa",s,"de",len(es)*(len(es)-1)//2,"pares","| alcanza" if env.gasto_info+sum(env.costos[q] for q in plan)<=env.presupuesto else "| NO alcanza")
for m,d in (("W06",2),("W06",12),("W08",2),("W08",14),("W10",2),("W10",12)):
    print(f"\n== {m} esperando {d}"); w,env,b=prefijo(m,d); es=resumen(b,env,w)
    if es==[frozenset()]: print("   todo normal: nada que explicar todavía"); continue
    juntas(b,env,es)
    if env.gasto_info+env.costos["entrada"]+env.costos["desagüe"]<=env.presupuesto: b.medir_("entrada"); b.medir_("desagüe"); resumen(b,env,w)
