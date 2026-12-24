# 09 · Separar causas

> **Corrección, 24 de diciembre de 2026.** La primera versión de esta etapa presentaba `causas.py` como el avance. **Ese programa no es Buffalo:** no usa su núcleo ni su explicador, es un método de diagnóstico escrito aparte. Además exageraba su ventaja (el plan fijo con que se comparó era débil), afirmaba sin avisar cuando no alcanzaba el dinero para comprobar y fallaba con causas fuera de los tamaños 0.5 a 4. Se conserva solo como rival. Sus resultados están en `resultados/metodo_aparte`.

En las etapas 01 a 08 una causa era solo un número, «salen 3 por minuto», y un número se obtiene restando. Aquí la misma pérdida puede venir de una fuga (crece con el nivel), una toma fija, un desagüe que saca más de lo que marca o una entrada que da menos. En operación normal **todas dan las mismas lecturas**; se separan al cambiar algo y ver cómo responden.

## Buffalo, con su núcleo

`buffalo_causas.py` no modifica `prototipos/nivel0`. Le agrega piezas, como ya hacía `ConPatron`:

| Lo hace el núcleo | Se le agregó |
| --- | --- |
| Retirar supuestos hasta que todo cuadre (`cortas`, `_mas_largas`) | Cinco supuestos nuevos, cuyas causas dependen del nivel o de las llaves |
| Entre qué valores cabe cada causa (`_rango`) | El margen de error de cada lectura, como desigualdad |
| Decir que nada de lo que conoce cuadra (`sin_pieza`) | Elegir el experimento por lo que separa y lo que cuesta, a partir de la idea de `que_probar` |

Nombra una causa solo si es la única que cuadra, si ninguna otra de más de 0.5 por minuto cabe junto a ella y si pasó una prueba posterior. Si no alcanza el dinero para esa prueba, dice «no sé».

## Resultado

Mundos nuevos (desde la semilla 200000). El rival es un plan fijo largo con un ajuste de mínimos cuadrados.

| Nombra bien / nombra una falsa | Buffalo, $100 | Ajuste, $100 | Buffalo, $40 | Ajuste, $40 |
| --- | ---: | ---: | ---: | ---: |
| Causas conocidas, 0.5 a 4 (300) | 84.7% / 0% | 86.0% / 0.3% | 39.0% / 0% | **86.0%** / 0.3% |
| Más grandes, 4 a 8 (150) | 76.7% / 0% | 84.7% / 2.0% | 24.0% / 0% | **84.7%** / 2.0% |
| Más chicas, 0.1 a 0.5 (150) | **86.7%** / 0% | 61.3% / 0% | 35.3% / 0% | 56.7% / 0% |
| Tres a la vez (150) | 72.7% / 0% | 81.3% / 1.3% | 11.3% / 0% | **81.3%** / 1.3% |
| Causa desconocida, 4 tipos (600): falsas | 1.0% | 1.7% | **0.5%** | 21.2% |

- **Con causas conocidas, el ajuste gana o empata y gasta menos.** Con $40 gana por mucho.
- **Buffalo casi no afirma cosas falsas.** Con $40, el ajuste nombra una causa falsa en 78% de los agujeros a media pared; Buffalo, en 0.7%.
- **El punto débil de Buffalo es elegir experimentos.** Gasta de más y se queda sin dinero para comprobar.

## Límites

- El mismo autor escribió los mundos, el programa y el rival. No es un examen.
- El cero con causas conocidas depende de que las lecturas cumplan el margen de error que se declara.
- En las causas chicas, omitir una menor de 0.5 no cuenta como error.
- El núcleo se atora a veces con cuatro causas en juego: a los 20 segundos se cuenta como «no sé» (28 casos de 1,350 con $100).
- La lista de causas está dada. Buffalo dice cuando ninguna cuadra, pero no propone una nueva.

```powershell
pip install numpy                              # solo lo usan los rivales
cd 09-separar-causas
python evaluar_buffalo.py 200000 300 100       # unos 10 minutos; en Windows, sin el tope de 20 segundos no corre: usar WSL
```
