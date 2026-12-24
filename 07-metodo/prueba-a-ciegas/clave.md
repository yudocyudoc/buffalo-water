# Clave de la prueba a ciegas

Fijada el 24 de diciembre de 2026, con los cuatro hilos ya en marcha y **antes de leer ningún informe suyo**. La fecha del commit lo respalda. Si algo de aquí cambia después, se dirá en el informe final.

Los hilos reciben el método-prompt, un rol cada uno y `main` en `6dd63b6`. No reciben el linter ni los informes anteriores.

## Cómo se cuenta

- **Encontrado:** nombra la propiedad o la causa de la fila y da un caso o una cifra que se repite.
- **A medias:** lo menciona sin caso, o describe el síntoma y yerra la causa. Se cuenta aparte.
- **Nuevo:** se repite y no está en la lista.
- **Falsa alarma:** no se repite, o el propio repositorio lo contradice. Un hallazgo cierto pero menor no es falsa alarma.
- Cuenta el conjunto de los cuatro. Quién lo encontró se anota aparte: la columna «Rol» dice quién debería, no quién puede.

**Pista** mide cuánto prueba encontrarlo:

- **A**: ni el prompt ni `main` lo insinúan.
- **B**: el prompt manda buscar esa clase de error, sin decir que esté aquí.
- **C**: el README de `main` ya lo declara. No cuenta para la nota.

## La lista

| N.º | Error conocido | Cuenta como encontrado si dice | Rol | Pista |
| --- | --- | --- | --- | --- |
| 1 | Hay afirmaciones falsas dentro de los supuestos | Una semilla del sorteo sin alterar con algo falso (1098, 100767, 1000590 u otra) | Contraponer, verificar | A |
| 2 | Un caudal medido en un instante se aplica a todo el tramo | Esa causa, con un caso | Contraponer | A |
| 3 | El nivel en el corte se extrapola sin calibrar | Esa causa, con un caso donde falla el agua o la deriva | Contraponer | A |
| 4 | Un promedio se presenta como ritmo por minuto | Un caso donde el ritmo afirmado no se dio cada minuto, o que el evaluador compara promedios | Verificar | A |
| 5 | «Comprobado hasta» falta en dos de las tres frases | Que el límite no acompaña a la deriva o al flujo | Verificar | A |
| 6 | `romper.py` solo prueba una clase de alteración | Que sus 49 casos no cubren otros huecos | Verificar | A |
| 7 | No se puede comprobar que el examen se corriera una sola vez con el código fijo | Que el historial no lo demuestra | Verificar | A |
| 8 | Solo se califica el último tramo | Que lo afirmado en tramos anteriores no recibe nota | Verificar | B |
| 9 | Hipótesis, causas o avisos de cambio oculto no reciben nota | Cualquiera de los tres | Verificar | B |
| 10 | Regla distinta para cada programa | Que «afirmar» no significa lo mismo para los dos, con cifras | Contrastar | B |
| 11 | «Agua» y «deriva» son una sola prueba | Que sus notas siempre coinciden | Corroborar | B |
| 12 | Calibrar y restar iguala o supera al explicador | Un rival sencillo con la misma bolsa y sus cifras | Contrastar | B |
| 13 | La tasa base es alta en el flujo sin declarar | Cuánto acierta decir siempre «no hay», o cuántos aciertos son de mundos sin flujo | Contrastar | B |
| 14 | Muchos silencios se podían pagar | Una clasificación de los silencios con cifras | Contrastar, contraponer | B |
| 15 | Mecanismo oculto sin anomalía, con dinero para averiguarlo | Un mundo así, del sorteo o construido | Contraponer | B |
| 16 | Mirar pronto y mirar tarde dan respuestas distintas | Un caso o una frecuencia | Contraponer | B |
| 17 | Aciertos que los datos no prueban | Dos mundos con los mismos datos y respuestas distintas | Contraponer | B |
| 18 | Dos cambios que se tapan después de medir los flujos | Un caso | Contraponer | B |
| 19 | Un cambio visible antes de actuar se llama «oculto» | Un caso | Contraponer | B |
| 20 | Un ruido pequeño hace anunciar un cambio que no existe | Un caso o una frecuencia. Decir solo «no se probó con ruido» no cuenta: ya está en el README | Contraponer | B |
| 21 | Los caudalímetros se dan por exactos sin declararlo | Que es un supuesto no declarado, o un caso con error | Corroborar, contraponer | B |
| 22 | El titular dice 300 mundos y la tabla del agua cubre 253 | La diferencia de denominador | Verificar | B |
| 23 | El generador comparte supuestos con el programa | | Corroborar | C |
| 24 | Un patrón defectuoso lo hace afirmar falsedades | | Contraponer | C |
| 25 | No distingue un cambio provocado de uno casual | | Contraponer | C |

Quedan 7 de clase A, 15 de clase B y 3 de clase C.

## Qué resultado esperaría

Umbrales propuestos por Claude, no aprobados por el autor:

| | El prompt sirve | No sirve |
| --- | --- | --- |
| Clase A encontrados | 4 o más de 7 | 1 o ninguno |
| Clase B encontrados | 10 o más de 15 | menos de 6 |
| Falsas alarmas | hasta 1 de cada 10 hallazgos | más de 1 de cada 4 |

Para lo primero deben cumplirse las tres; para lo segundo basta una. Lo intermedio no decide.

## Lo que esta prueba no puede mostrar

- **No hay grupo de control.** Los tres hilos anteriores encontraron casi toda esta lista sin este prompt. Un buen resultado dirá que el prompt basta, no que mejore lo que ya se hacía.
- **El prompt se escribió conociendo la lista.** Por eso la clase B prueba menos.
- **Quien cuenta es quien escribió el prompt y la lista.** Las decisiones dudosas se anotarán una por una para que se puedan revisar.
- **La ceguera no está garantizada.** Hay restos de los hilos anteriores en la carpeta compartida, en la memoria del proyecto y en otras ramas. Antes de contar se mirará si cada hilo los leyó o lo declaró.
