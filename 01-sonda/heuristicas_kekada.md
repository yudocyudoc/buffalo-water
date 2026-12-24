# Las heurísticas de KEKADA y qué le sirven a Buffalo

Fuente: Kulkarni y Simon, *The Processes of Scientific Discovery: The Strategy of Experimentation*, informe técnico de Carnegie Mellon, leído completo. Es la versión de informe. El artículo de *Cognitive Science* (1988) y la tesis de Kulkarni (1988) pueden diferir. Las páginas son las impresas en el informe.

## Lo principal

1. **El informe enumera 36 heurísticas, no 43.** La cifra de 43 es de la versión de 1990. Las que faltan probablemente estén en la tesis.
2. **KEKADA nunca duda de su método; Krebs sí.** El científico desconfió de su técnica y buscó cómo comprobarla. El programa no lo necesita (p. 32). Es la misma falla que el cierre en falso de Buffalo.
3. **La regla para abandonar un problema no existía.** Los autores la anotan como algo que quizá haga falta (p. 19).
4. **Las decisiones humanas se marcan con un asterisco**, y la meta declarada es quitarlos poco a poco (p. 21).

## Las 36 heurísticas

La columna "General" es una clasificación nuestra; el informe no las etiqueta una por una.

| Tipo | Qué hacen, en breve | General | En Buffalo hoy |
|---|---|---|---|
| Proponer problemas (5) | Llevar un método útil a procesos parecidos | Sí | No |
| | Convertir en foco un resultado que viola lo esperado | Sí | En parte: rehace las explicaciones, no cambia de foco |
| | Empezar por un caso particular de la clase | Sí | No aplica |
| | Estudiar el subproceso sospechoso | Sí | Sí, separa los flujos |
| | Delimitar el alcance de la sorpresa | Sí | **No** |
| Elegir qué estudiar (4) | Descartar lo que no se puede medir; atender la velocidad del proceso y su importancia; si no, al azar | Sí | Solo lo medible |
| Elegir con qué (4) | Descartar lo caro o no disponible; preferir lo más parecido; si no, al azar | Sí | Costo, sí |
| Proponer experimentos (6) | Comparar un paso con el proceso completo | Sí | En parte |
| | Probar A, B y A con B | Sí | **No combina acciones** |
| | Medir la proporción entre lo que entra y lo que sale | Sí | Sí, el balance |
| | Prueba larga con muy poca cantidad, para detectar un catalizador | En parte | **No hay prueba larga** |
| | Suponer un factor desconocido entre los ya relacionados y probarlo | Sí | **No** |
| | Repetir bajo condiciones distintas | Sí | **No** |
| Fijar expectativas (3) | Con experiencia previa: promedio y límites con tolerancia | Sí | Sin tolerancia |
| | Sin experiencia previa: un valor de partida | Sí | No |
| | Aprender lo esperado de una clase y usarlo en un caso nuevo | Sí | No |
| Generar hipótesis (10) | Toda una clase produce el efecto | Sí | No |
| | Falta algo que sí estaba en otra condición | Sí | No |
| | La falla está en un subproceso | Sí | Sí |
| | Relacionar la sorpresa con un hecho conocido | Sí | No; tampoco KEKADA sabía encontrar ese hecho |
| | El efecto conjunto es suma o interacción | Sí | No |
| | Quién aporta cada elemento, catalizador, intermediarios (5 reglas) | No, son de química | No aplica |
| Retirar hipótesis (2) | Demasiado esfuerzo sin encontrar un caso a favor | Sí | **No** |
| | Un solo experimento en contra | Sí | Riesgosa si el medidor falla |
| Ajustar confianza (2) | Sumar un indicio a favor o en contra. El informe anuncia tres reglas y lista dos | No | No aplica |

KEKADA no tenía reglas para ejecutar experimentos ni para modificar hipótesis. Una de las reglas de elección, la de velocidad, parece tener una errata: dice preferir el proceso más lento, pero en la simulación la rapidez cuenta a favor.

Un solo juego de experimentos podía aportar evidencia sobre dos hipótesis a la vez: probar el aminoácido, el amoníaco y ambos juntos (p. 23). La separación surge de las reglas; el programa no calcula cuál experimento discrimina mejor.

## Qué ayudaría con cada falla

| Falla de Buffalo | Heurística útil | Cómo se vería en el recipiente |
|---|---|---|
| Deriva y fuga que se tapan | Ninguna de KEKADA; la práctica de Krebs | Comprobar el medidor contra otro antes de cerrar |
| Fuga tardía | Prueba larga | Dejar correr y volver a leer |
| Fuga que depende del nivel | Alcance y condiciones distintas | Repetir con el recipiente más lleno o más vacío y ver si la fuga cambia |
| No saber cuándo dejar de explicar | Esfuerzo acumulado, extendido al problema | Contar experimentos que no eliminan ninguna explicación |
| Dos cambios a la vez | A, B y A con B | Aplicar cada acción sola y luego juntas |

La tercera es la más prometedora: da una forma de descubrir que falta una pieza **y** una pista de cuál es, sin biblioteca.

## Lo que conviene copiar del método

**Marcar quién decidió cada paso.** En dos de los tres recorridos simulados, el usuario tomó tres decisiones clave de investigación en cada uno. Es la misma auditoría que dio 4 de 96 en Buffalo, y sirve como medida de avance: cuántos asteriscos quedan.

**Preferir registros escritos en el momento.** Los autores ordenan las fuentes: los recuerdos son lo menos confiable, después los artículos publicados, y mejor las bitácoras diarias, porque quien las escribe todavía no conoce el final (pp. 2 a 4). Para reconstruir los nueve episodios hay que partir de commits, auditorías y respuestas guardadas, no de lo que recordamos ni de lo que resume un chat.

## Por qué no tomarlo como prueba

- El experimento decisivo, el de la ornitina, lo pusieron los autores en la lista sin que el programa tuviera un motivo (p. 25).
- En un punto no dejaron que explorara una posibilidad porque Krebs no lo había hecho (pp. 28 y 29).
- El programa no puede introducir conceptos que no se le dieron (p. 12). Es el mismo límite que las moléculas de Buffalo.
- Este informe simula un solo descubrimiento, ya conocido.

Muestra que se pueden extraer estrategias de un registro histórico y ponerlas en reglas. No demuestra que esas reglas descubran algo nuevo.
