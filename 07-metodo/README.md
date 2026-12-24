# 07 · Método

¿Cómo encontrar de forma sistemática los errores que hasta ahora aparecían uno a uno? Dos piezas:

- **[PROMPT.md](PROMPT.md)**: cuatro roles para cuatro hilos (verificar, corroborar, contrastar, contraponer) y un cruce final. Para lo que pide juicio.
- **`linter.py`**: once [reglas](REGLAS.md) que buscan contraejemplos. Para lo que se puede programar.

No modifica el explicador, el evaluador ni los resultados guardados.

```powershell
python reproducir.py usar linter.py 1000 300                      # el explicador en los mundos del examen, minuto y medio
python reproducir.py usar linter.py 1000 300 --espera tarde
python reproducir.py usar linter.py 1000 300 --programa restar    # otro programa, solo las reglas sobre lo que se afirma
python reproducir.py usar probar_linter.py                        # las pruebas del linter
```

Salida 0: sin contraejemplos. 1: con alguno. 2: algo quedó sin completar. Se probó en Linux, no en Windows.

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
| Falsos de las semillas 1098, 100767, 101765 y 1000590 | Sí, los cuatro | SOS-01 |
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

## Límites

- **El método-prompt no se ha probado.** Falta darlo a cuatro hilos que no conozcan los errores y ver cuáles encuentran.
- SOS-01 busca solo entre mundos que el sorteo puede producir, con una falla de cada clase como mucho. Con ruido o cambios graduales habría más mundos compatibles, no menos.
- El linter conoce los programas a través de `adaptador.py`. Otro problema necesita otro adaptador y otro buscador.
- Pasar el linter no aprueba nada.
