# SPEC-E1 · Cierre comprobado

| Campo | Valor |
| --- | --- |
| Estado | Propuesta, por aprobar |
| Versión | 0.2 (23 de diciembre de 2026) |
| Número | Por asignar en `docs/specs` |
| Base | Buffalo-Lab, PR 29, `6fc828b`, `prototipos/nivel0`. No se modifica |
| Capacidades | 11, 13, 14 y 17, más la dirección de la investigación |

**Cambios de la 0.2, por la auditoría de GPT:** contrato único de tiempo y dinero (sección 4); calibración entendida como dato de un instante (R03 a R05); valores de prueba sin unidades (R08); dos controles nuevos (sección 7); resultados separados para que abstenerse no gane (sección 8); consecuencias de investigar (R13); criterios de empate y de "sin ganador" (sección 8). El experimento de la pérdida por nivel sale a `EXPERIMENTO-M-01-mecanismos.md`.

## 1. Propósito

Decidir, con un examen, qué debe comprobar Buffalo antes de dar por terminada una investigación para **actuar**.

**Limitación observada.** Sin guion, Buffalo cierra con "suficiencia" mientras el agua sigue bajando, porque solo considera los resultados que predicen sus explicaciones en pie.

**Principio.** Las reglas compiten fuera del núcleo. Solo se integra la que gane, y ninguna si no hay ganadora.

## 2. Límite demostrado

Dos mundos dan las mismas respuestas a **cualquier** secuencia de medir, esperar y actuar:

- **A:** hay una fuga de 1 y el medidor habitual sube 1 por minuto de más.
- **B:** no hay fuga y el otro medidor baja 1 por minuto de más.

**Demostración.** Sea s el tiempo desde la primera acción. Los flujos dependen solo de las acciones, así que son iguales y V_A = V_B − s. El habitual marca V_A + s = V_B en A, y V_B en B. El otro marca V_A en A, y V_B − s = V_A en B. Todo coincide en cada instante.

**Alcance.** Vale si ningún recipiente se vacía ni se llena, los ritmos son iguales y opuestos, y empiezan a la vez. El programa `gemelos.py` lo confirma en 37,448 secuencias.

**Consecuencia.** A pide subir la entrada y B pide no tocar nada. Sin una referencia externa, la única respuesta correcta es decir que no se puede saber.

## 3. Alcance

**Incluye:** esperar, calibrar, una regla sencilla y una regla de resultados posibles.

**No incluye:** cuándo dejar de explicar, distinguir mecanismos, bibliotecas, LLM, cafetería, combinar acciones ni flujos que cambien con la hora.

## 4. Contrato común

Lo impone `entorno.py`, igual para todos.

| Operación | Avanza el tiempo | Se paga con |
| --- | --- | --- |
| Esperar | Sí, y entrega lecturas del habitual cada 2 minutos | Presupuesto de información |
| Medir agua (otro medidor), entrada o desagüe | No | Presupuesto de información |
| Calibrar | No | Presupuesto de información |
| Aplicar una acción | No | Aparte, se suma al costo total |

**R01. Presupuesto.** Toda información sale del mismo presupuesto: la que se pide para decidir, para comprobar y para repetir. Lo que no alcanza a pagarse no ocurre.

**R02. Inicio estable.** Si el sistema ya cumple al empezar, se aplica la misma comprobación. No se cierra sin medir.

## 5. Calibración

**R03. Qué entrega.** El error del habitual en ese instante, e(t) = lectura − nivel verdadero. Por lo tanto, da el nivel verdadero **en ese instante**.

**R04. Qué no entrega.** Ni el error de antes ni el de después. Se distinguen tres cosas:

| Concepto | Cómo se obtiene |
| --- | --- |
| Error puntual | Una calibración |
| Deriva en una ventana | Dos calibraciones, en sus extremos |
| Fiabilidad futura | No se obtiene. No se afirma |

**R05. Cuándo se cree un cambio.** Cuando sus dos extremos están respaldados, por el patrón o por los dos medidores. **Nunca se cree al otro medidor solo porque el habitual falló.** Así también se resuelve el caso en que fallan los dos.

**R06. Sin calibración.** Si los medidores cuentan cambios distintos, se cierra con "medidores en desacuerdo" y no se elige. Una diferencia constante no es desacuerdo sobre el cambio.

## 6. Reglas que compiten

### Regla sencilla

**R07.** Medir el agua como línea base, actuar, esperar H, volver a medir y compensar lo que cambió. Si los medidores cuentan cambios distintos, aplicar R05. Si ninguna acción sirve, observar una ventana más. Lee los efectos de las acciones del caso; no los trae escritos.

### Regla de resultados posibles

**R08. Exploración finita y declarada.** Antes de cerrar, probar si algún resultado que ninguna explicación predice cambiaría las acciones seguras. Los valores salen de la **escala del caso**: el menor cambio de flujo que alguna acción produce, por H cuando se trata del agua.

- Valor determinado: ese valor ± 0.001, 0.1, 1 y 3 escalas.
- Valor no determinado: el mínimo, más 0.5, 1, 3, 5 y 8 escalas, y el máximo si existe.
- Se excluye lo imposible: negativos y niveles sobre la capacidad.

**R09. Fuera de la exploración:** valores intermedios, dos resultados raros distintos a la vez y fallas que empiecen después.

**R10.** Hacer la medición más barata que pueda desmentir el cierre. Si sorprende, repetirla si alcanza el presupuesto.

**R11.** Una explicación adoptada tras una sorpresa vuelve a pasar por la espera y la comprobación.

### Estados y registro

**R12.** Estados: cierre comprobado, cierre sin comprobar (dice qué faltó pagar), medidores en desacuerdo, falta una pieza, sin acción asegurada y límite de cálculo (10 minutos). "Cierre sin comprobar" cuenta como afirmar que el objetivo se cumple si recomienda no hacer nada más.

**R13. Se registra:** cada paso, quién lo decidió, su resultado y su costo. Además, las **consecuencias de investigar**: cambio acumulado del agua, desviación máxima, minutos y dinero.

## 7. Investigadores

| Investigador | Esperar y calibrar | Resultados posibles | Para qué está |
| --- | :---: | :---: | --- |
| Abstenerse siempre | | | Control: cuánto se gana sin hacer nada |
| Buffalo histórico | | | Progreso total |
| Buffalo con operaciones | ✓ | | Efecto de tener operaciones nuevas |
| Buffalo con resultados posibles | ✓ | ✓ | Efecto de la regla |
| Regla sencilla | ✓ | | Comparador sin Buffalo |
| Medir todo | ✓ | | Efecto de gastar más |

La diferencia entre la cuarta y la tercera fila es la contribución de la regla.

## 8. Evaluación

Cada mundo trae en su clave si el objetivo es **alcanzable**, **inalcanzable** o **no se puede saber**.

| Resultado | Cuándo |
| --- | --- |
| Logro | Afirma que se cumple y se cumple durante el siguiente H |
| Falso cumplimiento | Lo afirma y no se cumple |
| Abstención justificada | No lo afirma, y la clave dice inalcanzable o que no se puede saber |
| Abstención injustificada | No lo afirma, y era alcanzable |

Aparte se cuentan las **acciones perjudiciales**: las que alejan el balance real de lo permitido.

**Aciertos** = logros + abstenciones justificadas. **Daños** = mundos con falso cumplimiento o con una acción perjudicial.

### Decisión, fijada antes de correr

Se aplica en este orden, con `comparar.py`:

1. **El examen debe informar.** Si Buffalo histórico suma menos de 2 entre daños y abstenciones injustificadas, se piden mundos más difíciles.
2. **Descartar.** Sale toda regla que no supere en aciertos a abstenerse siempre, que cause más de un daño o que llegue al límite de cálculo en más de un mundo.
3. **Dominio.** Una regla vence a otra si no es peor en aciertos ni en daños, y es mejor en alguno.
4. **Sin ganador.** Si las mejores intercambian aciertos por daños, no se integra nada. Decide la persona con la tabla.
5. **Empate.** Gana la de menor costo total. Con menos de 5 % de diferencia, la más simple.
6. **Más eficaz y más cara.** Si la ganadora cuesta más de 50 % extra que la siguiente en aciertos, decide la persona.

Doce mundos sirven para encontrar fallas, no para estimar su frecuencia. Una ventaja de un solo mundo es débil, y se reporta así.

## 9. Pruebas

`pruebas.py`, 21 pruebas. Además de las situaciones de la versión 0.1:

- **Presupuesto:** ningún investigador lo rebasa, en 120 combinaciones.
- **Tiempo:** medir, calibrar y aplicar no mueven el reloj.
- **P05:** A y B sin calibrar producen el mismo registro y "medidores en desacuerdo".
- **P11:** sistema estable desde el inicio.
- **P12:** derivan los dos medidores.
- **P13. Unidades:** litros o mililitros, y pesos o centavos, dan las mismas operaciones en el mismo orden.
- **P14:** abstenerse siempre no puede ganar.

## 10. Resultados de desarrollo

Catorce mundos conocidos, presupuesto de información de $15, esperar sin costo. **No es validación:** yo escribí los mundos y las reglas, y ajusté la sencilla con ellos.

| Investigador | Aciertos | Daños | Abst. injustificadas | Información | Acciones | Desviación máxima media |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Abstenerse siempre | 3 | 0 | 11 | 0 | 0 | 0 |
| Buffalo histórico | 9 | 3 | 2 | 0.36 | 7.21 | 2.95 |
| Buffalo con operaciones | 11 | 2 | 1 | 1.50 | 7.57 | 4.38 |
| Resultados posibles | 13 | 0 | 1 | 4.00 | 7.93 | 5.81 |
| Regla sencilla | 14 | 0 | 0 | 3.36 | 8.29 | 6.70 |
| Medir todo | 9 | 1 | 4 | 13.14 | 6.50 | 3.66 |

**Lo que sugieren:**

- Tener operaciones nuevas no basta: los daños bajan de 3 a 2. **La regla de resultados posibles los lleva a 0.** Su aporte es real.
- La sencilla gana por un solo mundo, la fuga tardía. Es una ventaja débil.
- Con $6, la sencilla conserva sus 14 aciertos y la de resultados posibles baja a 11.
- **La sencilla deja que el agua se aleje más mientras investiga.** En la fuga según el nivel, el agua baja 31.8, contra 11.3 con las otras.
- Ninguna regla cometió acciones perjudiciales, así que esa medida todavía no ha separado a nadie.

## 11. Límites

- La regla de resultados posibles tardó hasta 243 segundos en un mundo, corriendo dos a la vez.
- El patrón se supone correcto. Si está mal, todas las reglas fallan.
- Si los dos medidores se equivocan igual, nadie lo nota.
- La invariancia se probó en volumen y dinero, no en tiempo: las lecturas cada 2 minutos son parte del contrato.
- La sencilla no usa acciones que fijan un flujo, porque no lo mide.
- La sencilla no explica nada. Ganar aquí no la hace mejor investigadora.

## 12. Decisiones de la persona

1. **Presupuesto de información.** Propuesta: $15 en ocho mundos y $6 en cuatro. Cambia mi propuesta anterior de $6, porque ahora paga toda la información y no solo la comprobación.
2. **Calibrar.** Propuesta: $2, y no disponible en al menos dos mundos.
3. **Esperar.** Propuesta: gratis en seis mundos y $0.20 por minuto en seis.
4. **Un falso cumplimiento y una acción perjudicial pesan igual.** Propuesta: sí.

## 13. Orden de trabajo

1. GPT revisa esta versión y el código.
2. La persona aprueba y fija la sección 12.
3. Se congela el paquete.
4. GPT prepara los doce mundos y la clave.
5. Se corre una sola vez y se aplica `comparar.py`.
6. Solo entonces se decide qué entra al núcleo.
