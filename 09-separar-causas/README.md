# 09 · Separar causas

**Por qué una resta le ganaba a Buffalo.** En los mundos de las etapas 01 a 08, una causa es solo un número: «salen 3 por minuto». Un número se obtiene restando. No había nada que investigar.

Aquí la misma pérdida puede venir de una fuga (crece con el nivel), una toma fija, un desagüe que saca más de lo que marca o una entrada que da menos. En operación normal, **todas dan las mismas lecturas**. Solo se separan al cambiar algo y ver cómo responden.

## La solución ya existe

Se llama **diagnóstico activo**. Sus piezas, y de dónde salen:

| Pieza | Antecedente |
| --- | --- |
| Hay fallas que ninguna cuenta distingue: se entrega el conjunto equivalente, no una respuesta inventada | [Jiang, Sánchez y Bagajewicz 1999](https://scispace.com/pdf/on-the-performance-of-principal-component-analysis-in-3zk1s62ziu.pdf), fugas y medidores en plantas químicas |
| Guardar todas las explicaciones y medir lo que más las reduce | [de Kleer y Williams 1987](https://doi.org/10.1016/0004-3702%2887%2990063-4) |
| Admitir que la causa puede no estar en la lista | [de Kleer y Williams, modos de comportamiento](https://www.fs.isy.liu.se/Edu/Courses/DocDiagnos/CourseMaterial/sherlock.pdf) |
| Elegir la acción cuyas consecuencias no se traslapan entre causas | [Heirung y Mesbah 2019](https://doi.org/10.1016/j.arcontrol.2019.03.002), revisión |

El método de `causas.py`: guarda 21 explicaciones (ninguna, una o dos causas), borra las que contradicen una lectura, elige la prueba que más separa por peso y para cuando queda una, cuando nada separa o cuando se acaba el dinero.

## Resultado

2,000 mundos nuevos (semillas 100000 a 101999), $40 cada uno. Las lecturas llevan error, la calibración también. Todas las formas de investigar usan las mismas cuentas y solo cambian en cómo eligen las pruebas. Predecir es decir cuánto cambiará el agua con ajustes que nunca se probaron.

| | Nombra la causa exacta | Gasto | Predice bien | Predice mal | No sabe |
| --- | ---: | ---: | ---: | ---: | ---: |
| Restar y suponer que sigue igual | no puede | | 58.8% | 41.2% | 0% |
| Mirar sin tocar nada | 17.7% | $8.1 | 22.9% | 0% | 77.1% |
| Mover una cosa a la vez | 33.2% | $22.6 | 57.8% | 0% | 42.2% |
| El mejor de 400 planes fijos | 53.0% | $24.1 | 74.0% | 0% | 26.0% |
| Pruebas al azar | 51.3% | $30.2 | 76.0% | 0% | 24.0% |
| **Elegir la que más separa** | **71.8%** | **$20.4** | **82.9%** | 0% | 17.1% |

Con $100 la ventaja sobre el azar casi desaparece en aciertos (76.6% contra 75.3%), pero cuesta menos de la mitad ($21.6 contra $53.3).

### Cuando la causa no está en la lista

Porcentaje de 500 mundos de cada tipo donde afirma una causa falsa, con $40:

| | Sin comprobar | Con dos pruebas extra antes de afirmar |
| --- | ---: | ---: |
| Agujero a media pared | 11.6% | 0.2% |
| Pérdida a ratos | 1.6% | 0.4% |
| Pérdida que va creciendo | 8.4% | 0.0% |
| Pérdida con el cuadrado del nivel | 38.8% | 5.6% |
| Tres causas a la vez | 30.2% | 8.4% |

Comprobar antes de afirmar cuesta unos $14 más cuando la causa sí está en la lista.

## Límites

- **Es un ensayo de viabilidad, no un examen.** Yo escribí los mundos y el método. El examen debe escribirlo alguien que no conozca este código.
- **Los ceros de la primera tabla son por construcción:** las causas de la lista y los márgenes de error son los mismos en el mundo y en el método. La segunda tabla es la prueba menos favorable.
- **La lista de causas la puse yo.** El método separa causas; no las inventa. Cuando dice «ninguna de la lista», todavía no propone una nueva.
- **No todo tiene solución.** Si una palanca está bloqueada, hay causas que nada separa (`resultados/por_que_quedan.txt`).

```powershell
pip install numpy
cd 09-separar-causas
python evaluar_causas.py 100000 2000 40     # unos 2 minutos
python evaluar_causas.py 5000 500 40        # mundos que nadie ha visto
```
