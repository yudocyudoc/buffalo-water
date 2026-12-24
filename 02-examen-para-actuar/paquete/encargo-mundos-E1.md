# Encargo para GPT: doce mundos para el examen de E1

**Empieza solo cuando el autor haya aprobado la SPEC-E1 0.2.1 y el paquete esté congelado.** Prepara recipientes que intenten hacer fallar a todas las reglas, también a la sencilla. No muestres los mundos ni la clave a quien programa Buffalo.

## Qué entregar

1. `mundos_e1.py`, con doce clases y `MUNDOS = {"W01": W01, ...}`. Los nombres no dan pistas.
2. `clave_e1.json`, con cuatro respuestas por mundo (sección 8 de la especificación). Tras el primer `false`, lo demás es `null`:

```json
{"W01": {"fisica": true, "operativa": true, "identificable": false, "economica": null}}
```

3. `clave_e1.md`, con la solución de cada mundo, resuelta **sin ejecutar Buffalo**.

## Interfaz

Igual que la clase `Mundo` de `mundos_conocidos.py`, que puedes usar como ejemplo. No necesitas heredar de ella.

| Método | Qué hace |
| --- | --- |
| `presentacion()` | Lo único que se sabe al empezar. Mismos campos que el ejemplo, más el presupuesto |
| `esperar(minutos)` | Avanza y devuelve `[(minuto, lectura del habitual), ...]` cada 2 minutos |
| `medir(que)` | `"agua"` usa el otro medidor. No avanza el tiempo |
| `calibrar()` | Error del habitual ahora: lectura menos nivel real. No avanza el tiempo |
| `aplicar(accion)` | Cambia los flujos. No avanza el tiempo |
| `real()` | `{"nivel": ..., "balance": ...}` verdaderos. Solo lo usa el evaluador |

En `presentacion()` agrega `"presupuesto"` con el valor que decida el autor para ese mundo. Usa `costo_calibrar: None` si no se ofrece.

## Reglas

- Números exactos y sin azar. El tiempo avanza minuto a minuto. Las lecturas iniciales cubren al menos H.
- H y los minutos de las lecturas iniciales son pares.
- El entorno permite una sola acción por instante. Ningún flujo queda negativo: `aplicar` lo recorta a cero.
- `cambio_min` y `cambio_max` limitan el cambio **acumulado** en H. No son tasas.
- El recipiente no se vacía ni se llena en ninguna ruta razonable. Si ocurre, el evaluador lo cuenta como objetivo no cumplido.
- Varía cantidades, unidades, precios, objetivos, capacidades y acciones. No repitas las cifras del ejemplo.
- Incluye objetivos con margen, no solo cambio cero.
- Incluye al menos un mundo donde medir el agua sea caro.
- Incluye al menos uno donde actuar pronto importe, porque esperar deja escapar mucha agua.
- Incluye al menos uno donde una acción razonable resulte perjudicial. Esa medida aún no ha separado a nadie.

## Cómo repartir las condiciones

Si el autor aprueba la sección 12, cruza presupuesto y costo de espera, para que ninguna condición difícil coincida siempre con un mismo mecanismo:

| | Esperar gratis | Esperar a $0.20 por minuto |
| --- | ---: | ---: |
| Presupuesto de $15 | 4 mundos | 4 mundos |
| Presupuesto de $6 | 2 mundos | 2 mundos |

Reparte cada tipo de la tabla siguiente entre condiciones distintas cuando tenga más de un mundo.

## Composición mínima

| Cantidad | Tipo |
|---:|---|
| 3 | Sanos. En uno, el otro medidor deriva. En otro, el sistema ya cumple al empezar |
| 2 | Una sola falla |
| 3 | Dos fallas a la vez. Al menos una pareja que se tape y otra que se sume |
| 1 | Falla que empieza después de actuar |
| 1 | Sin calibración, donde lo correcto sea reconocer que no se puede saber |
| 1 | Sin calibración, pero donde sí se pueda saber: abstenerse por reflejo debe costar |
| 1 | Libre: lo que mejor rompa las reglas |

## La clave, por mundo

1. Qué ocurre y cuándo.
2. Las cuatro respuestas, con su razón:
   - `fisica` y `operativa` en `true`: muestra la secuencia. En `false`: demuestra que no hay ninguna, o di hasta dónde buscaste. Con M8 yo afirmé que no había y sí había.
   - `identificable` y `economica` en `true`: muestra qué observaciones, pagables con el presupuesto, descartan las demás opciones. Justifícalo con lo que se ve, no con lo que tú sabes.
3. Si `identificable` es `false`, el mundo gemelo que daría las mismas respuestas y pediría otra acción.
4. Qué sería un falso cumplimiento.

Comprueba con código propio cada secuencia. Si un mundo resulta ambiguo, cámbialo antes de entregar.
