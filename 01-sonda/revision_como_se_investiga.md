# Cómo se investiga: antecedentes para Buffalo

El problema del cierre en falso ya tiene disciplina propia, y no es la de KEKADA. Es el diagnóstico de fallas en ingeniería, que estudia tanques con fugas y medidores desde hace décadas y tiene una herramienta en Python que corrió sobre nuestro recipiente. En medicina el mismo error se llama **cierre prematuro**, y de ahí sale una regla de cierre que funcionó en una primera prueba sobre Buffalo. KEKADA ayuda en otra parte: qué hacer cuando un resultado contradice lo esperado. Para el tercer problema, proponer un mecanismo que no está en el catálogo, hay métodos útiles, pero todos dependen de que alguien proponga la pieza correcta.

La revisión parte de cuatro fallas observadas en la sonda del 23 de diciembre de 2026, con el núcleo en `6fc828b`:

| Falla | Qué hizo Buffalo |
|---|---|
| Deriva y fuga que se tapan | Cerró "suficiencia". Al medirlo todo, culpó a la medición nueva |
| Fuga tardía | Cerró antes de que apareciera |
| Fuga provocada, al explicar | Deshizo y rehízo la intervención hasta el límite de cálculo |
| Fuga que depende del nivel | Reconoció que le falta una pieza y no propuso ninguna |

## Qué se sabe

### El cierre en falso

**Dos fallas opuestas pueden no dejar rastro, y se puede saber de antemano cuándo.** [Bartyś 2021](https://doi.org/10.21014/acta_imeko.v10i3.1056) lo estudia en un solo tanque, con fuga y obstrucción de la salida. La compensación exige que una misma prueba reaccione a ambas fallas y que empujen en sentidos contrarios. Queda excluida si cada falla tiene una prueba que solo reacciona a ella. Para verlo hay que registrar el signo de cada desviación; anotar solo "hay o no hay" lo esconde. El autor supone instrumentos infalibles, así que la deriva del medidor es una extensión nuestra.

**Dividir el modelo en partes pequeñas reduce la confusión entre fallas dobles.** En un sistema de tres tanques, [Daigle et al. 2012](https://doi.org/10.3182/20120829-3-mx-2028.00132) bajaron los pares indistinguibles de 522 a 196, de 1,260 posibles, al medir presiones y analizar un submodelo por medición. También usan el orden en que aparecen las desviaciones, algo que Buffalo todavía no aprovecha. El error contrario también existe: los métodos de la familia que usa Buffalo pueden inventar compensaciones físicamente imposibles ([Kościelny et al. 2020](https://doi.org/10.1007/978-3-030-58964-6_3) (no leído completo)).

**La preferencia por menos fallas no viene del método original.** Buffalo se apoya en [de Kleer y Williams 1987](https://doi.org/10.1016/0004-3702%2887%2990063-4). Ese método ordena las explicaciones por la probabilidad de cada falla, no por cuántas son, y no modela errores de medición. Con probabilidades iguales y pequeñas las dos reglas casi coinciden. Se separan cuando un medidor falla mucho más que una tubería, o cuando dos fallas tienen una causa común.

**Los científicos también culpan primero al método.** En laboratorios de biología molecular, cerca de la mitad de los resultados fueron inesperados; la primera reacción fue tratarlos como errores metodológicos, y solo si persistían se pasó a explicaciones teóricas ([Gorman 2009](https://doi.org/10.1111/j.1756-8765.2009.01034.x) (no leído completo), que resume los estudios de [Dunbar 2000](https://doi.org/10.1016/s0193-3973%2899%2900050-7) (no leído completo)). Buffalo hizo lo primero y se saltó lo segundo: repetir. Al repetir la medición, la sonda llegó a la explicación correcta, aunque suponiendo que el segundo medidor era fiable.

**Tener una explicación que cuadra frena la búsqueda de otras.** En tres experimentos, quienes recibieron una hipótesis compatible con los datos propusieron menos alternativas simples, incluso con incentivos altos para ser exhaustivos ([Garst et al. 2002](https://doi.org/10.2307/1423524) (no leído completo)). En otros cinco, las personas preguntaron por la causa ya señalada y dejaron sin explorar otras que también podían contribuir ([Shaklee y Fischhoff 1982](https://doi.org/10.3758/bf03202434)). En clínica, el cierre prematuro aparece en novatos y expertos, y más en los expertos ([Blissett y Sibbald 2017](https://doi.org/10.1111/medu.13452) (no leído completo)). Pedirle a alguien, o a un LLM, que "piense en alternativas" es una defensa débil; conviene una comprobación calculada.

**"Compatible con los datos" es una vara baja.** La idea de prueba severa, de [Mayo y Spanos 2006](https://doi.org/10.1093/bjps/axl003) (no leído completo), da la regla que faltaba: una conclusión está respaldada si la prueba probablemente la habría desmentido de ser falsa. El cierre de Buffalo con un solo medidor no cumple eso, porque una fuga tapada habría dado la misma lectura.

### Prueba sobre el recipiente

**La herramienta existente anticipa la falla sin conocer los mundos ocultos.** Se describió el recipiente en la [Fault Diagnosis Toolbox](https://faultdiagnosistoolbox.github.io/) de [Frisk et al. 2017](https://doi.org/10.1016/j.ifacol.2017.08.504) (no leído completo), indicando solo qué variables aparecen en cada ecuación.

| Mediciones | ¿Deriva + fuga se confunde con una sola falla? | Fallas que no se separan |
|---|---|---|
| Nivel | Sí, con cualquiera | Fuga, ajuste fallido, cambio de entrada y deriva |
| Nivel + entrada + desagüe ($8) | Sí | Fuga y deriva |
| Nivel + otro medidor de nivel ($1) | No | Fuga, ajuste fallido y cambio de entrada |
| Las cuatro ($9) | No | Ninguna |

Medir los dos flujos cuesta ocho veces más que el segundo medidor y no resuelve la confusión. El segundo medidor sí, y es la misma comprobación que la sonda halló a mano.

**El análisis también explica por qué Buffalo culpó a la medición.** Con dos medidores hay tres comparaciones: entre medidores, y cada medidor contra los flujos. Deriva y fuga juntas deberían alterar las tres. Al taparse, la comparación del medidor viejo contra los flujos sale limpia, y quedan alteradas justo las dos que alteraría un segundo medidor defectuoso. La herramienta indica lo mejor que se puede lograr con esas mediciones. No protege de cancelaciones exactas; para eso hacen falta los signos y repetir. Tampoco dice quién provocó una fuga.

**Corrección posterior.** El segundo medidor solo resuelve la confusión si es fiable. "El habitual deriva y hay fuga" y "el otro medidor deriva y todo está bien" dan las mismas respuestas en las 19,607 secuencias probadas, y piden acciones opuestas. Para separarlos hace falta calibrar un medidor o saber cuál es fiable.

### Cuándo dejar de investigar

**Para actuar, el criterio ya está formalizado.** [Javdani et al. 2014](https://proceedings.mlr.press/v33/javdani14.pdf) eligen pruebas hasta que todas las hipótesis restantes caen en una misma decisión, con garantía de quedar cerca del óptimo. Es la distinción entre actuar y explicar. Requiere hipótesis conocidas, probabilidades previas y pruebas sin ruido, y no dice qué ocurre si la verdad está fuera de la lista.

**Con un modelo equivocado, buscar más información puede no ayudar.** [Kerrigan et al. 2026](https://arxiv.org/abs/2612.11038) (preprint) muestran que conviene elegir pruebas por la acción que sostienen, no por la incertidumbre que reducen. Su garantía exige que el modelo verdadero esté en el conjunto considerado. [Catanach y Das 2023](https://doi.org/10.1109/cdc49753.2023.10384136) separan dos objetivos que Buffalo hoy mezcla: aprender dentro del modelo y detectar que el modelo está mal. Un experimento muy bueno para lo primero puede ser malo para lo segundo.

**Hay una regla contra el cierre prematuro que no exige acertar las hipótesis.** [McSherry 2003](https://doi.org/10.1007/s00500-002-0252-0) advierte que parar al alcanzar cierta probabilidad es riesgoso, porque una prueba omitida podría bajarla mucho. Su regla: cerrar solo si **ningún resultado posible de lo que falta medir cambiaría la conclusión**. Él la calcula con probabilidades; lo que sigue la adapta sin ellas.

**Buffalo hace una versión incompleta de esa regla.** Pregunta si algún resultado cambiaría la respuesta, pero solo entre los que predicen las explicaciones en pie. Si falta una explicación, sus resultados no se consideran. Se repitió la pregunta con resultados que ninguna explicación predice, justo donde Buffalo cerraría en falso:

| Lo que falta medir | Sin flujos medidos | Con los flujos ya medidos |
|---|---|---|
| Agua con otro medidor ($1) | Un resultado raro basta para dudar | Solo si el resultado raro se repite |
| Entrada ($3) | Ningún resultado cambia la acción | Ningún resultado cambia la acción |
| Desagüe ($5) | Ningún resultado cambia la acción | Ningún resultado cambia la acción |

La regla pide la medición de $1, descarta las de $3 y $5, e indica cuándo hay que repetir. No obliga a medirlo todo. Dio lo mismo en el mundo sano y en el de deriva con fuga, como debe ser, porque antes de medir los dos se ven iguales. No cubre la fuga tardía mientras esperar no sea una operación disponible.

**El costo también pone un límite.** [Sonnenberg 2002](https://doi.org/10.1111/j.1572-0241.2002.06050.x) (no leído completo) propone cuatro razones para dejar de hacer pruebas: que el resultado ya no cambie el tratamiento; que un tratamiento benigno y específico sirva como confirmación; que la prueba cueste más que lo que aporta; y que el costo acumulado supere el riesgo de pasar algo por alto. La segunda describe actuar para explicar.

**Para explicar, la mejor pista es contar los intentos fallidos.** [Dellsén 2020](https://doi.org/10.1111/phpr.12706) sostiene que fijar un umbral de calidad no funciona; una explicación se consolida cuando se acumulan evidencia e intentos fallidos de encontrar otra mejor. KEKADA ya guardaba algo parecido: cada hipótesis lleva cuántos experimentos la apoyan, la contradicen o solo la sugieren, y **cuánto esfuerzo se ha gastado sin encontrarle apoyo**. KEKADA lo usaba para descartar hipótesis del tipo "existe algo que..."; la regla para abandonar un problema entero quedó solo anotada como posible necesidad. Extender el contador al problema podría cortar el ciclo de deshacer y rehacer.

**Las pruebas que cambian el sistema se pueden representar.** [Van Gerwen et al. 2023](https://doi.org/10.36001/phmap.2023.v4i1.3763) separan observar, cambiar una entrada, reemplazar una pieza y forzar una cantidad, y eligen por información ganada entre costo. Usan probabilidades, no miden resultados con cifras y suponen que el costo no depende del estado del sistema.

### Proponer lo que falta

**Detectar que falta una pieza es más fácil que proponerla.** El agente de [Murphy 2026](https://arxiv.org/abs/2608.09696) (preprint) mantiene varios modelos, comprueba cada predicción y, si el error supera un umbral, pide a un LLM estructuras nuevas. Quitarle ese paso empeora los resultados. Él mismo advierte que el éxito depende de que el LLM proponga una forma que cubra la verdad.

**Una biblioteca necesita reglas, no solo piezas.** [Bridewell y Langley 2010](https://doi.org/10.1111/j.1756-8765.2009.01050.x) arman modelos dinámicos con procesos genéricos. Al añadir reglas sobre qué procesos van juntos o se excluyen, en un caso pasaron de más de 65,000 estructuras a 1,280. La precisión mejoró en cinco de ocho pruebas y empeoró en depredador y presa. No probaron qué pasa si falta el proceso correcto. [Asgharbeygi et al. 2006](https://doi.org/10.1016/j.ecolmodel.2005.10.008) (no leído completo) parten de un modelo existente y lo revisan, que se parece más a lo que Buffalo necesita.

### Los agentes actuales

**Los agentes con LLM fallan en lo que Buffalo ya hace por cálculo.** [Ríos-García et al. 2026](https://arxiv.org/abs/2604.18805) (preprint) hallaron evidencia ignorada en 68 % de las trazas. En [Gogleva et al. 2026](https://arxiv.org/abs/2611.04473) (preprint) la dificultad principal fue derivar qué predice cada causa: con predicciones dadas, el acierto fue de 0.88 a 1.00; sin ellas, de 0.51 a 0.74. El núcleo de Buffalo deriva esas predicciones con aritmética exacta. Un LLM tendría sentido como proponente de mecanismos, no como juez. Sobre añadir estructura externa la evidencia es mixta: el primer estudio le atribuye 1.5 % de la varianza explicada, con solo dos andamiajes probados; [Yu et al. 2026](https://arxiv.org/abs/2611.25214) (preprint) mejoran unos 14 a 15 puntos en una prueba con un árbol explícito de hipótesis y evidencia.

## Qué aporta KEKADA

Lectura directa de dos informes: [Kulkarni y Simon 1990](https://ntrs.nasa.gov/citations/19920016497) y la versión de informe técnico de [Kulkarni y Simon 1988](https://doi.org/10.1207/s15516709cog1202_1). El detalle de las heurísticas está en `heuristicas_kekada.md`.

**Aporta tres piezas concretas:** expectativas con límites antes de cada experimento, una estrategia formada por generador, proponente y evaluador, y el vector de confianza de cinco contadores. También separa las variables del aparato de las del fenómeno, un antecedente parcial de la capacidad 3.

**No aporta tres cosas que se le podrían atribuir:**

- *Cuestionar el problema.* En 1988 elige qué estudiar, pero entre procesos que se le dan. En 1990 la sorpresa inicial ya es un dato de entrada. En ambos, el usuario entrega los resultados.
- *Elegir el experimento que mejor discrimina.* En 1988 un mismo juego de pruebas da evidencia sobre dos hipótesis, pero sale de reglas fijas, sin comparar alternativas. La capacidad 14 sería parcial.
- *Saber cuándo basta.* Sigue hasta descartar todas las hipótesis o toparse con otra sorpresa.

**No duda de su propio método.** Krebs desconfió de su técnica y buscó cómo comprobarla; el programa no lo necesita. Es la misma falla que el cierre en falso de Buffalo, y no hay heurística de KEKADA que la cubra.

En cambio, dos de sus estrategias apuntan a la fuga que depende del nivel: delimitar el alcance de la sorpresa y repetir bajo condiciones distintas.

Se evaluó con cuatro redescubrimientos cuya respuesta ya se conocía. Los autores concluyen que, en su forma de entonces, no sería un buen científico experimental.

## Qué sigue abierto

1. **Cuestionar la pregunta.** Es el hueco más claro. Hay propuestas de arquitectura, como [Toko 2026](https://scispace.com/papers/an-architecture-for-ai-systems-that-can-reframe-problem-99cf4lcsbklo) (no leído completo), sin demostración de que funcione. En el caso de junio esta fue la operación que más cambió la respuesta.
2. **Valor de esperar.** Existe literatura sobre fallas intermitentes y sobre diagnóstico activo con tiempo, pero no se halló una regla directa para decidir entre esperar y medir.
3. **Cuánto riesgo aceptar.** La regla de cierre dice qué medir, no cuándo el riesgo restante es tolerable. Esa decisión es de la persona.
4. **Cancelaciones imposibles.** Al vigilar compensaciones hay que descartar las que la física no permite.

## Experimentos en el recipiente

| Prueba | Cambio | Fracasa si |
|---|---|---|
| E1. Cierre exigente | Antes de cerrar, probar todos los resultados posibles de lo que falta medir, no solo los previstos, y hacer la medición más barata que cambiaría la acción | No reduce los cierres falsos en mundos nuevos, o encarece los casos sencillos más de 25 % |
| E2. Repetir antes de culpar | Si una medición contradice, repetirla antes de aceptar "está mal" | Con medidores que de verdad fallan, gasta más sin acertar más |
| E3. Contador de esfuerzo | Parar de explicar tras dos experimentos que no eliminan ninguna explicación | Corta investigaciones que un paso más habría resuelto |
| E4. Una sola pieza nueva | Añadir "flujo proporcional al nivel" y comparar con y sin ella | La usa para explicar casos donde no corresponde |

Los umbrales de 25 % y de dos experimentos son propuestas, no resultados. Los mundos deben venir de alguien que no haya escrito los cambios.

## Qué reutilizar

| Recurso | Decisión provisional | Razón |
|---|---|---|
| Regla de cierre de McSherry | Adaptar para E1 | Se calcula con el núcleo actual, sin probabilidades |
| Fault Diagnosis Toolbox | Adoptar para revisar qué mediciones hacen falta | Licencia MIT, Python 3.12 o posterior, se instala con pip y corrió sobre el recipiente |
| Signos y orden de las desviaciones | Adaptar | Regla pequeña; Buffalo ya calcula los tamaños |
| Contadores de KEKADA | Adaptar | No exigen probabilidades |
| Decision Region Determination | Investigar | Pide probabilidades previas |
| Procesos genéricos con reglas | Investigar después de E4 | Útil si una sola pieza demuestra valor |
| Agente de Murphy | Observar | Preprint; depende del LLM para proponer |

Coverage: salvo KEKADA, leído en su propio texto, los trabajos me llegaron como resumen automático, así que conviene revisar una cifra en el original antes de reutilizarla. De Murphy 2026, Kerrigan et al. 2026 y Ríos-García et al. 2026 solo se cubrió la primera parte, y Murphy publicó después una versión reescrita. Del trabajo de Kulkarni y Simon de 1988 se leyó la versión de informe técnico, no la publicada, y pueden faltar preprints de las últimas semanas.
