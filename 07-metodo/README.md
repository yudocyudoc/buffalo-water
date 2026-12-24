# 07 · Método

¿Cómo encontrar de forma sistemática los errores que hasta ahora aparecían uno a uno? Dos piezas:

- **[PROMPT.md](PROMPT.md)**: cuatro roles para cuatro hilos (verificar, corroborar, contrastar, contraponer) y un cruce final. Para lo que pide juicio.
- **`linter.py`**: catorce [reglas](REGLAS.md) que buscan contraejemplos. Para lo que se puede programar.

No modifica el explicador, el evaluador ni los resultados guardados.

```powershell
python reproducir.py usar linter.py 1000 300                      # el explicador en los mundos del examen, minuto y medio
python reproducir.py usar linter.py 1000 300 --espera tarde
python reproducir.py usar linter.py 1000 300 --programa restar    # otro programa, solo las reglas sobre lo que se afirma
python reproducir.py usar probar_linter.py                        # las pruebas del linter
```

**Para revisar un cambio**, guarda una corrida antes y compárala después. Es el uso que mejor resultado dio:

```powershell
python reproducir.py usar linter.py 5000 60 --json "$HOME\antes.json"
# ...cambia el explicador o el evaluador...
python reproducir.py usar linter.py 5000 60 --contra "$HOME\antes.json"
```

Salida 0: sin contraejemplos. 1: con alguno. 2: algo quedó sin completar. Con `--contra`, 1 significa que algo empeoró. Se probó en Linux, no en Windows.

## Qué encuentra de lo que ya se sabía

Las reglas se escribieron **conociendo** estos errores. Que los encuentre comprueba que funcionan, no que encuentren los que nadie ha visto.

| Error ya conocido | ¿Lo ve? | Regla |
| --- | --- | --- |
| El evaluador solo juzga el último tramo | Sí: 213 de 213 afirmaciones anteriores no mueven la nota | COB-01 |
| Avisos de cambio oculto e hipótesis sin nota | Sí | COB-01 |
| Reglas distintas para los dos programas | Sí: 176 de 300 mundos cambian de nota al cambiar el nombre | SIM-01 |
| «Agua» y «deriva» son una sola prueba | Sí | EVI-01 |
| Faltaba un rival sencillo | Sí en el agua y la deriva. En el flujo oculto no lo marca: «restar» acierta más, pero tiene un falso | RIV-01 |
| El generador comparte supuestos con el programa | En parte: seis supuestos que nunca fallan. No sabe quién escribió los mundos | GEN-01 |
| Falsos de las semillas 1098, 100767, 101765 y 1000590 | Sí, los cuatro | SOS-01, FAL-01 |
| Dos fallas que se tapan después de medir los flujos | Sí, como posibilidad: avisa de que los datos la admiten, aunque ahí no ocurriera | SOS-01 |
| Un promedio presentado como ritmo (semilla 1029, comprueba tarde) | Sí | RIT-01 |
| Falta «comprobado hasta» en dos de tres frases | Sí: 100 frases sin límite | ALC-01 |
| Inventa un cambio oculto con ruido de 0,01 | Sí | PER-01 |
| Mirar pronto y mirar tarde dan respuestas distintas (GPT) | Sí: 41 de los 229 mundos donde actuó, con tres tiempos | TIE-01 |
| Mecanismo oculto sin anomalía (GPT; semilla 1229) | Sí, y dice qué medir y cuánto quedaba | SIL-01 |
| Dinero mal gastado antes de cerrar | **No**: solo mira lo que queda al final | |
| Un cambio visible antes de actuar se llama «oculto» | **No** directamente: avisa de que el sorteo nunca lo prueba | GEN-01 |
| El titular dice 300 mundos y la tabla cubre 253 | **No**: lo busca el rol de verificar | |
| No distingue una fuga provocada de una casual | **No**: lo busca el rol de contraponer | |
| No se puede probar que el examen se corriera una sola vez | **No**: no está en el código | |

## Qué encontró que no se sabía

**Muchos aciertos sobre el flujo oculto no estaban probados.** En 41 de los 63 aciertos del explicador, otro mundo del mismo sorteo da exactamente los mismos datos y lo afirmado sería falso en él. En los 41 lo afirmado resultó cierto. La causa es la ya conocida: mide los flujos en un instante y los da por constantes en todo el tramo.

Sobre el agua pasa lo contrario: 234 de sus 235 afirmaciones del último tramo sí están sostenidas.

**«Restar y vigilar» tiene el mismo problema.** Es el programa de la etapa 06, que no se usó para escribir las reglas. En las semillas 20000 a 20299, 78 de sus 127 afirmaciones sobre el flujo oculto no están sostenidas. Sus cero falsos allí tampoco son una garantía.

Esto no dice que fallen a menudo. En mundos sorteados el explicador falló en 27 de 5,078. Dice que «0 falsos» mide la suerte del sorteo, además del razonamiento.

## ¿Detecta errores que nadie le contó?

Correrlo otra vez sobre el mismo programa daría los mismos errores. Por eso `errores_a_proposito.py` mete errores nuevos, de uno en uno, en copias temporales, y también cambios correctos que no deberían molestarle. Cada lista se fijó en un commit antes de correrla.

| | Detecta | Se le escapan | Se cae | Sin efecto en esas semillas | Avisos ante cambios correctos |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vuelta 1: 29 errores, semillas 4000 a 4059 | 14 | 8 | 1 | 6 | 1 de 4 |
| **Vuelta 2: 15 errores nuevos, semillas 5000 a 5047** | **11** | **3** | 0 | 1 | 1 de 5 |

**La vuelta 1 salió peor de lo que dice su 14.** Solo 8 los señaló una regla que tuviera que ver con el error; los demás fueron de rebote. De los 9 errores del evaluador notó 2, los dos de rebote. Los fallos eran del linter:

- No probaba al evaluador con respuestas de verdad conocida. Un evaluador roto pasa inadvertido si el programa no dice nada falso. Ahora lo hace JUE-01.
- No leía el informe escrito: no vio un «sube» donde bajaba. Ahora lo hace TXT-01.
- Mezclaba «no está probado» con «es falso». Ahora FAL-01 lo separa.
- SIM-01 se movía con cualquier cambio. Al comparar ya solo cuenta si los dos programas reciben el mismo dinero.

**La vuelta 2 es la que cuenta**, porque sus errores no se usaron para corregirlo. De los 11, uno (calibrar dos veces) lo notó de rebote. Se le escaparon tres: dos datos internos del informe (el error del medidor y los minutos) y una tabla que siempre imprime 0 falsos. El aviso ante un cambio correcto es discutible: preguntar siempre por el flujo oculto produce más afirmaciones sin probar.

Al repetir la primera lista en las semillas 5000 a 5047 detecta 21 de 29, escapan 6, uno lo hace caer y uno no tiene efecto. Avisa en 2 de 4 cambios correctos: uno es otra redacción de «comprobado hasta», que ALC-01 no reconoce. Prueba poco, porque se corrigió mirando esos errores.

En el explicador real las tres reglas nuevas no encuentran nada que no se supiera: el evaluador califica bien 3,931 de 3,931 respuestas de prueba, el texto coincide con lo calculado y solo la semilla 1098 es falsa.

**Todavía se escapa:** informar una sola hipótesis y callar las otras, no partir el tramo cuando algo cambia, un sorteo que deja de producir derivas y lo que solo pasa en dos o tres mundos de la muestra.

## Límites

- **Los errores a propósito los eligió quien escribió las reglas.** Un 11 de 15 no es una tasa de detección para errores reales. Falta una lista escrita por otro.

- **El método-prompt no se ha probado.** Se empezó una prueba a ciegas y se detuvo para probar antes el linter.
- SOS-01 busca solo entre mundos que el sorteo puede producir, con una falla de cada clase como mucho. Con ruido o cambios graduales habría más mundos compatibles, no menos.
- El linter conoce los programas a través de `adaptador.py`. Otro problema necesita otro adaptador y otro buscador.
- Pasar el linter no aprueba nada.
