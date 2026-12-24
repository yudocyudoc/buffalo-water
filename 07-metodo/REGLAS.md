# Reglas del linter

Cada regla protege una propiedad general. Ninguna menciona una semilla ni un error concreto. «Origen» dice si viene del linter de [buffalo-lab](https://github.com/yudocyudoc/buffalo-lab/tree/auditoria/linter-cientifico/linter_cientifico) o es nueva.

## Sobre el examen

| Regla | Propiedad | Cómo busca el contraejemplo | Cuándo se equivoca | Origen |
| --- | --- | --- | --- | --- |
| COB-01 | Si cambia algo que el informe afirma, cambia la nota | Altera o quita una afirmación cada vez y vuelve a calificar | Señala también lo que se deja sin nota a propósito y se declara | Nueva; la idea de universo declarado viene de `soporte.py` |
| SIM-01 | La nota no depende del nombre | Presenta el mismo programa por las dos puertas del evaluador, y mira si reciben el mismo dinero | Si las reglas distintas son deliberadas, hay que publicar las dos tablas | ID-01 |
| EVI-01 | Dos preguntas con la misma nota siempre son una prueba | Compara las notas mundo a mundo | Pueden coincidir por casualidad con pocos mundos | EVI-01, propuesta y sin programar |
| RIV-01 | Ningún rival más simple iguala al programa | Corre «restar» y «confiado» con la misma bolsa | «Restar» responde solo por 2 minutos: ganar ahí no es ganar en el horizonte | Nueva |
| GEN-01 | Cada supuesto del sorteo falla en algún mundo | Cuenta en cuántos mundos se rompe cada uno | Solo conoce seis supuestos, escritos a mano | PRE-01 |
| JUE-01 | El evaluador pone la nota correcta a respuestas de verdad conocida | Le da la verdad, dos cifras falsas, el signo cambiado y un silencio | Solo prueba el último tramo, que es el que hoy se califica | Nueva, tras la primera prueba |
| TIE-01 | Lo que acaba de pasar, lo que pasa y lo que se mantiene se califican aparte | Compara las tres respuestas en el mismo mundo | Solo mira el agua. «Se mantiene» es aquí el promedio del horizonte | Nueva, por la observación de GPT |

## Sobre el programa

| Regla | Propiedad | Cómo busca el contraejemplo | Cuándo se equivoca | Origen |
| --- | --- | --- | --- | --- |
| FAL-01 | Lo afirmado es cierto en el lapso que dice haber comprobado | Compara el promedio con la historia, en todos los tramos | Necesita la clave: solo sirve en mundos simulados | Nueva, tras la primera prueba |
| TXT-01 | Lo que se lee es lo que se calculó y lo que se hizo | Compara la frase, el gasto y la acción con los datos y el registro | Conoce la redacción actual; otra puede dar una falsa alarma | Nueva, tras la primera prueba |
| SOS-01 | Lo afirmado es cierto en todos los mundos que dan los mismos datos | Busca todos los mundos del sorteo compatibles con lo observado, sin muestrear | Trata igual un mundo raro que uno probable. No dice que la afirmación sea falsa, sino que no está probada | LIM-01, propuesta y sin programar |
| RIT-01 | Un ritmo «por minuto» es cierto en cada minuto | Compara con la historia minuto a minuto | Si el informe dijera «en promedio», no aplicaría | Nueva |
| ALC-01 | Lo afirmado dice hasta cuándo se comprobó | Mira la frase escrita cuando el tramo sigue después de lo comprobado | Reconoce una sola redacción del límite | ALC-01, propuesta y sin programar |
| SIL-01 | No calla si le quedaba con qué averiguarlo | Pregunta al propio programa si tenía un plan concluyente y pagable al cerrar | No ve el dinero gastado mal antes de cerrar | Nueva, por la pregunta de KEKADA |
| PER-01 | Un error de 0,01 no cambia una conclusión tajante | Añade ese error a un solo instrumento, en 60 mundos | El README ya declara lecturas exactas: es un límite, no un incumplimiento | PRE-01 |

## Lo que no se rescató

- **JUS-01, OBS-01, REF-01, CUA-01 y VIA-01** dependen de los censos, lemas y vías de adjudicación de buffalo-lab. Aquí no tienen a qué aplicarse.
- **DIM-01** (cambiar de unidad no cambia la conclusión) sí serviría. Queda pendiente.
- Los adaptadores están atados a commits antiguos de buffalo-lab. Se tomó la disciplina, no el código: códigos de salida 0, 1 y 2, contar lo que no se completó y exigir a cada regla un caso que deba pasar.

## Añadir una regla

1. Escribe la propiedad sin mencionar el error que la inspiró.
2. Intenta refutar la regla: busca un programa correcto que la viole.
3. Prepara un caso que deba señalar y otro que deba dejar pasar, y ponlos en `probar_linter.py`.
4. Córrela en un programa que no usaste para escribirla.

Así apareció ya un error del propio linter. COB-01 solo alteraba el valor, y una afirmación que ya era falsa sigue siendo falsa al alterarla. El evaluador de control lo delató; ahora la regla también prueba a quitarla.

Y antes de darla por buena: mete el error a propósito en `errores_a_proposito.py`, junto con un cambio correcto parecido, y fija la lista antes de correr.
