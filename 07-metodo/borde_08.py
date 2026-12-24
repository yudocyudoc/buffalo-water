"""El error que encontró la revisión de la etapa 08: una frase «SI…» falsa aunque su condición se cumpla.

    python reproducir.py usar borde_08.py          necesita la etapa 08 en el repositorio

El lapso va del minuto a hasta b sin incluir b. Los flujos medidos en b son los que rigen DESPUÉS. Si algo cambia justo en b y se compensa,
la resta mezcla el agua de antes con los flujos de después. Al final, seis mundos del sorteo, sin alterar, donde pasa."""
import sys
import evaluar_b as EB
import explicador_b as B
from casos_b import Caso
from entorno import Entorno

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    m = Caso([("deriva", 8, 1), ("entrada", 10, -1), ("otro", 10, 1)]); env = Entorno(m, 60); print(B.redactar(B.ExplicadorB(env).investigar()))
    print("\nLa verdad, minutos 8 a 11 (entrada, desagüe, flujo sin declarar):", [(t, *(int(m.historia[t][q]) for q in ("entrada", "desagüe", "flujo sin declarar"))) for t in range(8, 12)])
    print("\nQué anota el evaluador de la 08 en mundos del sorteo:")
    for s in (1714297, 2203093, 5189244, 5920177, 5966835, 6337264):
        r = EB.una(s)[1]["segunda"]; print(f"  {s}: frases falsas {r['frases falsas']}, SI… {r['si']}")
