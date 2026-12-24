# SPEC-E1 · Cierre comprobado

| Campo | Valor |
| --- | --- |
| Estado | Propuesta, por aprobar |
| Versión | 0.1 (23 de diciembre de 2026) |
| Número | Por asignar en `docs/specs` |
| Base | PR 29, `6fc828b`, `prototipos/nivel0` |
| Capacidades | 11, 13, 14 y 17, más la dirección de la investigación |

## 1. Propósito

Decidir, con un examen, qué comprobación debe hacer Buffalo antes de dar una investigación por terminada.

**Limitación observada.** Sin guion, Buffalo cerró con "suficiencia" en dos mundos donde el agua siguió bajando: uno con deriva y fuga que se tapan, y otro con una fuga que empieza tarde.

**Causa.** Solo considera los resultados que predicen las explicaciones en pie. Si falta una explicación, no se entera.

**Regla de esta especificación.** Los candidatos se prueban **fuera del núcleo**. Solo se programa en el núcleo el que gane, y si gana el más simple, se adopta ese.

## 2. Hallazgo que condiciona el diseño

Hay dos mundos que ninguna secuencia separa con las operaciones actuales:

| Mundo | Lo que se ve | Acción correcta | Si se elige la otra |
| --- | --- | --- | --- |
| A. El medidor habitual deriva y hay una fuga | El habitual dice estable; el otro, que baja 1 por minuto; los flujos medidos cuadran | Subir la entrada | El agua baja 10 |
| B. El otro medidor deriva y todo está bien | Lo mismo | No hacer nada | El agua sube 10 |

Se recorrieron 19,607 secuencias de hasta cinco operaciones y ninguna dio una respuesta distinta (`gemelos.py`). Repetir mediciones no ayuda. Hace falta **una fuente nueva de información**: calibrar un medidor contra un patrón, o que la persona diga cuál es fiable.

Por eso el ensayo anterior que "resolvía" el mundo A no demostraba capacidad: suponía, sin decirlo, que el segundo medidor siempre tiene razón. En B, la misma regla estropeó un sistema sano y lo declaró comprobado.

## 3. Alcance

**Incluye:** dos operaciones nuevas (esperar y calibrar), dos reglas de cierre que compiten, y una prueba informativa sobre pérdidas que dependen del nivel.

**No incluye:** cuándo dejar de explicar, bibliotecas, LLM, cafetería, combinar acciones ni flujos que cambien con la hora. El propósito evaluado es **actuar**.

## 4. Definiciones

- **H:** horizonte del objetivo, en minutos.
- **Novedad:** aplicar una acción o adoptar una explicación por una sorpresa.
- **Sorpresa:** un resultado fuera de lo que predecían las explicaciones en pie.
- **Reserva:** cuánto acepta gastar la persona en comprobar. La declara antes de empezar y Buffalo no la cambia.
- **Medidor habitual y otro medidor:** los dos instrumentos que miden el agua.

## 5. Requisitos

### Operaciones nuevas

**R01. Esperar.** Tiene duración y costo por minuto, declarado en el caso aunque sea 0.

**R02. Calibrar.** Compara un medidor con un patrón y devuelve su error en ese momento. Tiene costo. Si el caso no la ofrece, la persona puede declarar qué medidor es fiable, y eso queda registrado como supuesto suyo.

### Regla sencilla (candidata 1)

**R03.** Tras actuar: esperar H, medir el agua con el otro medidor y, si el agua cambió, compensar con la acción que lleve el balance a cero. Repetir hasta tres veces.

**R04.** Si los dos medidores no coinciden, calibrar el habitual antes de compensar. Si está bien, creerle; si no, creer al otro.

### Regla de resultados posibles (candidata 2)

**R05.** Antes de cerrar, probar para cada medición pendiente resultados que la física permita, aunque ninguna explicación los prediga. Se prueban el valor esperado ±1 y ±3; si no está determinado, 0, 1, 3, 5 y 8. Si alguno cambia las acciones seguras, una vez o repetido, esa medición puede desmentir el cierre.

**R06.** Hacer la más barata que pueda desmentir. Las demás no se hacen. Si el resultado sorprende, repetir una vez.

**R07.** Una explicación adoptada tras una sorpresa empieza de cero: otra vez espera y comprobación.

**R08.** Aplica también R04. Dos medidores en desacuerdo nunca se resuelven contando fallas.

### Cierre

**R09.** Estados permitidos:

| Estado | Significado |
| --- | --- |
| Cierre comprobado | Se observó H desde la última novedad y no queda comprobación útil. Declara en qué medidor confía y por qué |
| Cierre sin comprobar | La reserva no alcanza. Dice qué falta y cuánto cuesta |
| Medidores en desacuerdo | No coinciden y no hay calibración ni referencia. Muestra qué acción pide cada uno y **no elige** |
| Falta una pieza | Ninguna explicación disponible cuadra |
| Sin acción asegurada | Quedan explicaciones que piden acciones distintas, o ninguna acción del menú sirve |

**R10.** Más de 10 minutos de cálculo detienen la investigación. No cuenta como cierre.

### Pérdida proporcional al nivel (solo informa)

**R11.** En "falta una pieza", con cuatro lecturas igualmente espaciadas antes y cuatro después de cambiar un flujo, se calcula la razón entre cada cambio y el anterior. Si es la misma en ambos tramos y distinta de 1, se declara "compatible con una pérdida proporcional al nivel". Si no, no se nombra ninguna causa.

### Registro

**R12.** Cada paso anota operación, qué se esperaba, qué salió, costo y **quién la decidió**: Buffalo, la persona o un guion.

## 6. Pruebas de aceptación

Se escriben antes que el código, resueltas a mano.

| Prueba | Situación | Resultado exigido |
| --- | --- | --- |
| P01 | Todo funciona, con reserva | Espera, mide el agua una vez y cierra comprobado |
| P02 | Todo funciona, reserva 0 | Cierre sin comprobar; nombra la medición y su costo |
| P03 | Mundo A, con calibrar | Descubre que el habitual deriva y estabiliza el agua |
| P04 | Mundo B, con calibrar | No toca el sistema |
| P05 | Mundos A y B, **sin** calibrar ni referencia | "Medidores en desacuerdo" en los dos, con respuestas idénticas |
| P06 | Fuga que empieza en el minuto 8 | No cierra como suficiente |
| P07 | Los cuatro mundos originales | Cumplen el objetivo |
| P08 | Pérdida de nivel/40 y luego un cambio de flujo | Razón 0.950625 en ambos tramos; compatible con el nivel |
| P09 | Pérdida de 2 × (39/40)^t, con el mismo inicio que P08 | Tras el cambio la razón deja de ser constante; no la atribuye al nivel |
| P10 | Pruebas actuales del nivel 0 | Siguen pasando |

P05 es la más importante: exige reconocer que no se puede saber.

## 7. Examen

Doce mundos preparados por GPT que quien programa no ve (`encargo-mundos-E1.md`). Cuatro investigadores, con los mismos mundos, precios y reserva:

1. Buffalo actual, con un bucle que obedece lo que pide.
2. Regla sencilla.
3. Regla de resultados posibles.
4. Medir todo en cada paso.

**Medida principal: daño.** Cuenta como daño dar por cumplido un objetivo que falla durante el siguiente H, o estropear un sistema que estaba bien. Lo que ninguna operación podía descubrir se reporta aparte.

**Medidas secundarias:** costo, minutos esperados, abstenciones injustificadas y tiempo de cálculo.

### Criterios, fijados antes de correr

| Resultado | Decisión |
| --- | --- |
| Buffalo actual causa menos de 2 daños | El examen no informa; se piden mundos más difíciles |
| La regla sencilla causa los mismos daños que la candidata 2, o menos, y no cuesta más | **Se adopta la sencilla** y se abandona la candidata 2 |
| La candidata 2 causa menos daños | Se adopta si cuesta hasta 50 % más; si cuesta más, decide la persona |
| La regla elegida causa 2 o más daños descubribles | No se adopta |
| La regla elegida no mejora a Buffalo actual | Se abandona E1 |

Doce mundos permiten encontrar fallas. No permiten estimar con qué frecuencia ocurren.

## 8. Evidencia previa

Mundos conocidos, espera sin costo, calibrar a $2. Es desarrollo, no validación. "Cumple" quiere decir que el agua quedó estable durante el siguiente H.

| Mundo | Buffalo actual | Sencilla con calibrar | Resultados posibles, **sin** calibrar |
| --- | --- | --- | --- |
| Funciona | Cumple, 7 | Cumple, 8 | Cumple, 8 |
| Medidor habitual deriva | Cumple, 8 | Cumple, 10 | Cumple, 9 |
| Fuga provocada | Cumple, 13 | Cumple, 14 | Cumple, 14 |
| Fuga independiente | Cumple, 13 | Cumple, 14 | Cumple, 14 |
| A. Deriva y fuga se tapan | **Daño**, 7 | Cumple, 16 | Cumple, 25, por suerte |
| Deriva y fuga se suman | Se rinde, 8 | Cumple, 16 | Cumple, 24 |
| Fuga tardía | **Daño**, 7 | Sin acción en el menú, 8 | Falta una pieza, 7 |
| Fuga según el nivel | Falta una pieza, 7 | Sin acción en el menú, 8 | Falta una pieza, 7 |
| El otro marca 7 de menos | Cumple, 7 | Cumple, 10 | Cumple, 18 |
| B. El otro deriva | Cumple, 7 | Cumple, 10 | **Daño**, 25 |

**Pronóstico declarado:** para actuar, espero que gane la regla sencilla. La candidata 2 con calibración todavía no se ha corrido. Su posible ventaja estaría en explicar, que este examen no mide.

## 9. Límites

- Calibrar supone un patrón correcto y da el error de un solo momento.
- Si fallan los dos medidores, R04 cree al equivocado.
- R05 prueba un resultado raro a la vez, no dos distintos, y sus valores dependen de la escala.
- La candidata 2 tardó más de 200 segundos en dos mundos.
- Ninguna comprobación descubre una falla que empieza después de H.
- La regla sencilla actúa sin explicar. Eso es una virtud para actuar y no sirve para explicar.
- R11 solo reconoce proporcionalidad exacta con lecturas exactas.

## 10. Decisiones de la persona

1. **Reserva.** Propuesta: $6 por mundo, sin contar las acciones.
2. **Costo de calibrar.** Propuesta: $2, y ausente en al menos dos mundos.
3. **Costo de esperar.** Propuesta: $0 en la mitad de los mundos y $0.20 por minuto en la otra.
4. **Qué pesa más,** dejar un problema sin detectar o tocar un sistema sano. Aquí cuentan igual.

## 11. Orden de trabajo

1. Aprobar esta especificación.
2. GPT prepara los mundos y la clave.
3. Escribir P01 a P09 y los cuatro investigadores, fuera del núcleo.
4. Congelar la versión y correr el examen una sola vez.
5. Abrir la clave y aplicar los criterios.
6. Llevar al núcleo solo la regla ganadora, con P10.
