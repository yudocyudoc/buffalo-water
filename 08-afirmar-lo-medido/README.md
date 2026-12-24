# 08 · Afirmar solo lo medido

Tres revisiones independientes de la etapa 05 encontraron que el explicador **sí afirmaba cosas falsas**. Casi todas venían de una sola causa: daba por constante durante varios minutos lo que solo había visto en un instante. Esta versión la corrige sin tocar la 05.

## Qué cambia

| Frase | Qué significa |
| --- | --- |
| **MEDIDO** | Cuánto cambió el agua entre dos calibraciones. Es una resta: un total y su promedio, no un ritmo |
| **SI nada cambió en ese lapso** | La entrada o salida sin declarar. Depende de una condición, y ahora se dice |
| **SUPONGO** | Las explicaciones más simples |
| **NO SÉ** | Lo que falta, y desde qué minuto |

Además reconoce los cambios anteriores a la intervención, y si sobra dinero pregunta por flujos ocultos aunque nada parezca raro.

## Resultado

6,000 mundos nuevos (semillas 300000 a 305999), 5,105 con patrón. El código se fijó en el commit anterior a la corrida. Se juzgan **todas** las frases, minuto a minuto, no solo el último tramo.

| | Primera versión | Segunda versión |
| --- | ---: | ---: |
| Mundos con alguna frase falsa | 239 | **0** |
| Encontró el flujo sin declarar, de 1,849 donde lo había | 721 | 745 |
| Contesta sobre el flujo sin declarar | 1,479 | 2,066, siempre con su condición |
| Gasto medio | $9.51 | $10.49 |

De las 3,224 frases con «SI…», en 1 la condición no se cumplía.

**El cero no es mérito de razonar.** Lo MEDIDO es restar dos calibraciones exactas y no puede salir falso mientras el patrón sea perfecto. El valor está en no decir de más.

`casos_b.py` muestra los cinco ejemplos mínimos que rompían la primera versión.

## Lo que sigue en pie de las revisiones

- **Una regla que solo resta contesta más sobre flujos sin declarar.** En las semillas 20000 a 20999: 394 respuestas contra 343 de esta versión y 242 de la primera. Para decir *cuánto*, Buffalo no hace falta.
- **Nadie ha examinado las causas.** El examen califica cantidades. Lo que Buffalo podría aportar, nombrar la causa y predecir una intervención nueva, está sin probar.
- **Sin ruido.** Las lecturas son exactas. Con 0.01 de error en ellas, la primera versión veía cambios ocultos inexistentes en los 253 mundos; esta no se ha probado.
- **Los caudalímetros también se dan por exactos.** Son un segundo patrón que la etapa 05 no declaraba.
