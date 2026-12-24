"""Dos preguntas que siguen al contraste: ¿cambia la respuesta entre mirar pronto y mirar tarde?, y ¿qué pasa con un flujo oculto que no
deja nada raro a la vista? No modifica el explicador.      python preguntas.py desde cuantos"""
import sys
from collections import Counter
from fractions import Fraction as F
from multiprocessing import Pool
import explicador as X
from contraste import AGUA, MEDIDOR, OTRO, por_la_pendiente, vigilar
from entorno import Entorno, SinFondos
from evaluar import juzgar, media
from mundos_azar import Azar


class PreguntaSiempre(X.Explicador):
    """El mismo explicador, con una diferencia: pregunta por el flujo sin declarar aunque no vea nada raro."""
    def algo_raro(self): return True

def al_terminar(env, accion):
    """Solo usa precios, que se conocen desde el principio: calibrar y restar en los dos últimos minutos del horizonte."""
    if accion: env.aplicar(accion)
    if env.H > 2: env.esperar(int(env.H) - 2)
    v0, t0, h0 = env.calibrar(), env.ahora, env.habitual; env.esperar(2); agua = (env.calibrar() - v0) / 2
    return {AGUA: agua, MEDIDOR: (env.habitual - h0) / 2 - agua, OTRO: agua - env.medir("entrada") + env.medir("desagüe")}, t0, env.ahora

def dos_medidores(env, accion):
    """Sin patrón: si los dos medidores cuentan lo mismo se les cree. Es una suposición, no una deducción."""
    if accion: env.aplicar(accion)
    if env.H > 2: env.esperar(int(env.H) - 2)
    t0, h0, o0 = env.ahora, env.habitual, env.medir("agua"); env.esperar(2); h, o = env.habitual - h0, env.medir("agua") - o0
    e, d = env.medir("entrada"), env.medir("desagüe")
    return ({OTRO: h / 2 - e + d} if h == o else {}), t0, env.ahora

def historia(s, accion):
    """Lo que de verdad pasa por minuto en el horizonte que sigue a la acción, si después nadie toca nada."""
    m = Azar(s)
    if accion: m.aplicar(accion)
    m.esperar(3 * m.H); return m.historia[m.H:]

def correr(s, clase):
    m = Azar(s); env = Entorno(m, m.bolsa); b = clase(env, "pronto"); r = b.investigar(); t = r["tramos"][-1]
    hasta = t["comprobado hasta"] if t["comprobado hasta"] is not None else t["hasta"]
    return m, env, b, r, juzgar(m, t["afirma"], t["desde"], hasta), t["desde"], hasta

def una(s):
    m, env, b, r, j, desde, hasta = correr(s, X.Explicador); u, H, ahora = m.u, m.H, int(env.ahora)
    accion = next((x["operacion"][8:] for x in env.registro if x["operacion"].startswith("aplicar")), None)
    t1 = m.t1 if m.t1 is not None else H; p = m.precio; out = {"calibra": m.calibra, "bolsa": m.bolsa, "accion": accion, "juicio": j[OTRO], "raro": r["cambio oculto"] or b.algo_raro(), "gasto": float(env.gasto_info)}
    # ---- pronto y tarde, con varias definiciones
    prom = lambda xs: sum(xs) / len(xs); out["difiere"] = {}
    for nombre, a in (("acción del explicador", accion), ("acción según la pendiente", por_la_pendiente(Entorno(Azar(s), 99))), ("siempre B", "B"), ("sin actuar", None)):
        a = None if a == "no hacer nada" else a; h = [x[AGUA] for x in historia(s, a)[:H]]
        out["difiere"][nombre] = {"media 0-2 contra media del horizonte": prom(h[:2]) != prom(h), "media 0-2 contra los dos últimos minutos": prom(h[:2]) != prom(h[-2:]), "algún cambio después del minuto 2": any(x != h[1] for x in h[2:]), "algún cambio en el horizonte": len(set(h)) > 1}
    # ---- las tres preguntas, según lo que informó el explicador después de actuar
    ts = [t for t in r["tramos"] if t["hasta"] > t1 ] or r["tramos"][-1:]; H2 = m.historia
    v = ts[0]["afirma"].get(AGUA); real = media(H2, t1, t1 + 2, AGUA) if accion and ahora >= t1 + 2 else None
    out["acaba"] = "calla" if v is None or real is None else "acierta" if v == real else "FALSO"
    v = ts[-1]["afirma"].get(AGUA); out["ahora"] = "calla" if v is None else "FALSO" if v != H2[ahora - 1][AGUA] else "acierta" if ts[-1]["comprobado hasta"] == ahora else "acierta, sin comprobar hasta el final"
    completo = accion and all(AGUA in t["afirma"] for t in ts) and ahora >= t1 + H
    out["todo el horizonte"] = bool(completo) and all(t["afirma"][AGUA] == media(H2, max(t["desde"], t1), t["hasta"], AGUA) for t in ts)
    out["llega"] = ahora >= t1 + H; m.esperar(H); out["sigue"] = None if v is None else all(x[AGUA] == v for x in m.historia[ahora:ahora + H])
    # ---- el flujo oculto
    real = [x[OTRO] for x in m.historia]; cuando = m.fallas.get("otro", (None,))[0]
    out["programado"] = "otro" in m.fallas; out["en el lapso"] = any(real[int(desde):int(hasta)]); out["al terminar"] = bool(real[ahora - 1]); out["alguna vez"] = any(real[:ahora])
    base = 4 + p["entrada"] + p["desagüe"]; out["mínimo"] = float(base + 2 * m.minuto)
    out["con la clave"] = m.calibra and cuando is not None and base + m.minuto * (cuando + 2 + (cuando % 2)) <= m.bolsa
    out["sin la clave"] = m.calibra and base + m.minuto * H <= m.bolsa; out["antes sí"] = any(t["afirma"].get(OTRO) for t in r["tramos"][:-1])
    out["queda"] = float(env.presupuesto - env.gasto_info); out["flujos"] = p["entrada"] + p["desagüe"]
    # ---- otras estrategias
    est = {"explicador": (j, out["gasto"], out["en el lapso"], ahora - t1)}
    m2, e2, _, _, j2, a2, z2 = correr(s, PreguntaSiempre); est["explicador que pregunta siempre"] = (j2, float(e2.gasto_info), any(x[OTRO] for x in m2.historia[int(a2):int(z2)]), int(e2.ahora) - t1)
    fs = {"restar y vigilar": vigilar, "restar al terminar": al_terminar} if m.calibra else {"creer a los dos medidores": dos_medidores}
    for nombre, f in fs.items():
        w = Azar(s); e = Entorno(w, w.bolsa)
        try: afirma, a, z = f(e, accion)
        except SinFondos: afirma, a, z = {}, e.ahora, e.ahora
        est[nombre] = (juzgar(w, afirma, a, z), float(e.gasto_info), any(x[OTRO] for x in w.historia[int(a):int(z)]), int(e.ahora) - t1)
    if m.calibra: est["según los precios"] = est["restar al terminar" if out["sin la clave"] else "explicador"]
    out["estrategias"] = est; return s, out


if __name__ == "__main__":
    a, n = int(sys.argv[1]), int(sys.argv[2])
    with Pool() as p: todo = dict(sorted(p.imap_unordered(una, range(a, a + n), chunksize=8)))
    C = lambda xs: dict(sorted(Counter(xs).items(), key=str)); cal = [r for r in todo.values() if r["calibra"]]
    print(f"{n} mundos, {len(cal)} con patrón\n\n== 1. PRONTO Y TARDE (mundos con patrón donde difiere el cambio del agua)")
    for nombre in cal[0]["difiere"]: print(f"  {nombre:28}", {k: sum(r["difiere"][nombre][k] for r in cal) for k in cal[0]["difiere"][nombre]})
    dif = [r for r in cal if r["difiere"]["acción del explicador"]["media 0-2 contra media del horizonte"]]; igual = [r for r in cal if r not in dif]
    for nombre, rs in (("difieren", dif), ("no difieren", igual)):
        rs = [r for r in rs if r["accion"]]
        print(f"  Explicador donde {nombre} y actuó ({len(rs)}):\n     qué acaba de ocurrir {C(r['acaba'] for r in rs)}\n     qué ocurre ahora {C(r['ahora'] for r in rs)}\n     llegó al final del horizonte {sum(r['llega'] for r in rs)}; afirmó bien el agua en todos sus tramos {sum(r['todo el horizonte'] for r in rs)}\n     lo último que afirmó, ¿sigue igual otro horizonte? {C(r['sigue'] for r in rs)}")
    print("\n== 2. FLUJO OCULTO")
    for nombre, rs in (("con patrón", cal), ("sin patrón", [r for r in todo.values() if not r["calibra"]])):
        q = [r for r in rs if r["juicio"] == "no afirma"]; hay = [r for r in q if r["al terminar"]]
        print(f"  {nombre}: silencios {len(q)} | flujo programado {sum(r['programado'] for r in q)}, en el lapso juzgado {sum(r['en el lapso'] for r in q)}, vivo alguna vez {sum(r['alguna vez'] for r in q)}, vivo al terminar {len(hay)}")
        dorm = [r for r in q if r["programado"] and not r["alguna vez"]]; print(f"    programado pero nunca vivo: {len(dorm)}, sin haber actuado {sum(not r['accion'] for r in dorm)}")
        for tit, g in (("SÍ había al terminar", hay), ("NO había al terminar", [r for r in q if not r["al terminar"]])):
            print(f"    {tit} ({len(g)}): vio algo raro / no {sum(r['raro'] for r in g)} / {sum(not r['raro'] for r in g)} | alcanzaba sin la clave {sum(r['sin la clave'] for r in g)}, y de esos sin nada raro {sum(r['sin la clave'] and not r['raro'] for r in g)} | alcanzaba solo con la clave {sum(r['con la clave'] and not r['sin la clave'] for r in g)} | lo afirmó en un tramo anterior {sum(r['antes sí'] for r in g)}")
        print("    con flujo vivo, sin nada raro:", [(s, r["bolsa"], r["mínimo"], r["sin la clave"]) for s, r in todo.items() if r in hay and not r["raro"]][:12])
    ciegos = {s: r for s, r in todo.items() if r["al terminar"] and not r["raro"]}; print("  flujo vivo sin nada raro, en todos los mundos:", len(ciegos), "de", sum(r["al terminar"] for r in todo.values()), "| preguntando siempre lo encuentra en:", [s for s, r in ciegos.items() if r["estrategias"]["explicador que pregunta siempre"][0][OTRO] == "acierta"])
    print("\n== 3. INVESTIGAR SIEMPRE (flujo sin declarar: acierta / calla / falso; agua: acierta / falso)")
    for nombre, rs in (("con patrón", cal), ("sin patrón", [r for r in todo.values() if not r["calibra"]])):
        for e in rs[0]["estrategias"]:
            x = [r["estrategias"][e] for r in rs]; c, w = Counter(j[OTRO] for j, *_ in x), Counter(j[AGUA] for j, *_ in x)
            print(f"  {nombre} {e:32} {c['acierta']:4} /{c['no afirma']:4} /{c['FALSO']:3} | agua {w['acierta']:4} /{w['FALSO']:3} | había {sum(h for _, _, h, _ in x):4}, encontró {sum(h and j[OTRO] == 'acierta' for j, _, h, _ in x):4} | gasto {sum(g for _, g, _, _ in x) / len(x):6.2f} | minutos {sum(t for *_, t in x) / len(x):5.1f}")
    ns = [r for r in cal if not r["raro"]]; print("  sin nada raro y con patrón:", len(ns), "| medir los dos flujos cuesta en promedio", round(sum(r["flujos"] for r in ns) / len(ns), 2), "| alcanzaba lo que sobró en", sum(r["queda"] >= r["flujos"] for r in ns), "| con flujo vivo", sum(r["al terminar"] for r in ns))
