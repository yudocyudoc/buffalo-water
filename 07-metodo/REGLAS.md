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

## El linter científico de buffalo-lab, en el agua (`cientifico.py`)

Sus [once reglas](https://github.com/yudocyudoc/buffalo-lab/blob/auditoria/linter-cientifico/linter_cientifico/REGLAS.md), con el mismo identificador. **EVI-01 y ALC-01 se llaman igual que dos reglas de arriba, pero miran otra cosa**: aquella EVI-01 mira las preguntas del examen y aquella ALC-01, la redacción.

| Regla | Propiedad | Precondiciones | Cómo busca el contraejemplo | Qué NO debe señalar (intento de refutarla) |
| --- | --- | --- | --- | --- |
| ID-01 | Cambiar nombres u orden no cambia lo que se concluye ni lo que se hace | Mismo mundo, precios, acciones y dinero | Renombra flujos, depósito y acciones; invierte el orden en que se presentan; reparte la entrada en dos tomas para tener un orden que invertir; intercambia dos mediciones del mismo instante | Cambiar qué hace una acción es otro experimento. El número de «medición 1» depende del orden: se compara por su minuto |
| OBS-01 | Quitar un dato ajeno no cambia lo que se calcula con los otros | El dato no es operando: ni calibración, ni extremo, ni borde de tramo | Quita una lectura intermedia, o los caudales, y vuelve a deducir | Quitar un operando sí debe cambiarlo |
| REF-01 | Una contradicción a la vista pesa más que un dato que falta | Frase que necesita que nada cambie; quedan los tres datos que no están en línea | Abre un hueco en otro minuto y mira si la frase sobrevive | Si se quita el propio contraejemplo, la refutación puede desaparecer |
| PRE-01 | Todo supuesto del que depende una frase va escrito | Los mundos del sorteo que dan los mismos datos | Entre los mundos donde se cumple lo que la frase declara, busca uno donde sea falsa, y dice qué supuesto añadido la salvaría | El diccionario tiene tres supuestos: si ninguno basta, lo dice |
| JUS-01 | La frase dice lo mismo que prueba la cuenta | Dos calibraciones prueban un promedio | Mantiene la cuenta y cambia el predicado: ¿hay un mundo con los mismos datos donde «cada minuto» sea falso? | «En promedio» está justificado y pasa |
| EVI-01 | Una copia del mismo dato no es otra prueba | Mismo instrumento, instante y valor | Repite una medición ya hecha y vuelve a deducir | Dos mediciones iguales en minutos distintos sí son dos pruebas |
| ALC-01 | Un dato de otro lapso no cambia lo dicho de este, y una frase se apoya en datos de su lapso | Frase sobre un lapso ya cerrado | Altera la última calibración; mira de qué minuto son los caudales usados | Alterar la calibración propia sí debe cambiarla: también se comprueba |
| CUA-01 | «Cuadra una» no es «no hay otra», y «suma cero» no es «no hay» | Texto del informe | Compara las hipótesis calculadas con las escritas; busca «no hay» donde solo se probó una suma | Una entrada y una salida ocultas iguales dan los mismos datos que ninguna. Decir «en total» basta |
| VIA-01 | Si dos caminos discrepan, se conserva lo que sostiene cada uno | Al menos dos calibraciones | Con una contradicción, ¿sigue la resta de calibraciones? El flujo calculado, ¿cabe en alguna hipótesis del propio informe? | Callar el camino que sí falló es correcto |
| DIM-01 | Cambiar de unidad, de reloj o de nivel de referencia no cambia la conclusión | Conversión exacta, también en precios por unidad y objetivo | Pasa a galones, multiplica por mil, empieza una hora después, mide desde otro nivel | Cambiar solo la etiqueta sí se nota. No se cambia la escala del tiempo: el contrato fija pasos de 2 minutos, y otro paso es otro experimento |
| LIM-01 | «No me alcanzó» no se confunde con «no se puede saber» | Mismo mundo con otro presupuesto | Si calla, repite con $999. Con $6, comprueba que no diga lo contrario del mismo lapso | Callar sin patrón diciendo que sin él no se sabe está bien |

Las once tienen a qué aplicarse. Se había escrito aquí que JUS-01, OBS-01, REF-01, CUA-01 y VIA-01 no: era un error. Se confundió la propiedad con los censos y lemas en los que nació.

**Qué se sabía al escribirlas.** PRE-01 incluye en su diccionario el supuesto que falla en el PR 2, y la mitad de ALC-01 que mira los minutos de los caudales se escribió conociendo ese error. Que lo encuentren prueba que funcionan, no que lo habrían descubierto. ID-01 y CUA-01 se escribieron sabiendo que el informe corta la lista en ocho; que el corte dependa de los nombres salió al correrlas.

**Límites.** PRE-01 y JUS-01 solo conocen los mundos del sorteo. LIM-01 no distingue por qué el programa calla teniendo dinero: puede ser imposible o que no lo intentara. CUA-01 y LIM-01 leen el texto y dependen de su redacción.

## Añadir una regla

1. Escribe la propiedad sin mencionar el error que la inspiró.
2. Intenta refutar la regla: busca un programa correcto que la viole.
3. Prepara un caso que deba señalar y otro que deba dejar pasar, y ponlos en `probar_linter.py`.
4. Córrela en un programa que no usaste para escribirla.

Así apareció ya un error del propio linter. COB-01 solo alteraba el valor, y una afirmación que ya era falsa sigue siendo falsa al alterarla. El evaluador de control lo delató; ahora la regla también prueba a quitarla.

Y antes de darla por buena: mete el error a propósito en `errores_a_proposito.py`, junto con un cambio correcto parecido, y fija la lista antes de correr.
