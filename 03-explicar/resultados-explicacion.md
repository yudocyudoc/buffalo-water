# Qué averigua Buffalo cuando su propósito es explicar

Los doce mundos del examen, con su presupuesto y su contrato. Ni el núcleo ni el paquete congelado se modificaron. El bucle externo está en `explicar.py`.

En cada mundo hay tres partes: **Buffalo dice** (copiado de su salida), **realidad** (clave y código de GPT) y **lectura de Claude** (interpretación mía).

- **Buffalo solo:** el nivel 0 tal cual. No sabe esperar para comprobar ni calibrar.
- **Buffalo con operaciones:** el de «resultados posibles» de E1. La diferencia es la pregunta: en vez de «¿cambiaría la acción?», «¿cambiaría la explicación?». Además recibe la lectura del otro medidor cuando no coincide; en E1 esa lectura se descartaba.

## W01

**Realidad.** Sano. B compensa la caída.

**Investigó:** aplicar B, esperar 6 = 1848, esperar 6 = 1848, medir agua = 1848. Gastó $4.4 en información. Terminó: cerró: ningún dato pendiente cambiaría la explicación.

**Buffalo dice:**

- Qué ocurrió (1 explicación en pie):
  - nada fuera de lo previsto
- Agua ahora: 1848. Cambio por minuto: 0 (real: 0).
- Efecto directo de «B» en el cambio por minuto: 6.
- Evidencia que pide: ninguna. Razones de cierre: suficiencia.
- Otras historias que cuadran con una falla más: 0.

**Buffalo solo dice:** nada fuera de lo previsto.

**Lectura de Claude.** Correcto.

## W02

**Realidad.** Fuga de 1000 por minuto desde la intervención.

**Investigó:** medir entrada = 6000, aplicar B, esperar 6 = 802000, medir entrada = 6000. Gastó $4 en información. Terminó: se acabó el dinero: no alcanza para medir agua.

**Buffalo dice:**

- Qué ocurrió (5 explicaciones en pie):
  - la intervención provocó «otra salida» (tramo 2)
  - «desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2)
  - «desagüe» no quedó como se pidió (tramo 2)
  - el medidor empezó a desviarse (tramo 2)
  - «otra salida» apareció por su cuenta (tramo 2)
- Agua ahora: entre 802000 y 808000. Cambio por minuto: entre -1000 y 0 (real: -1000).
- Efecto directo de «B» en el cambio por minuto: entre 3000 y 4000.
- Evidencia que pide: medir agua, desagüe ($10). Razones de cierre: indistinguibilidad.
- Otras historias que cuadran con una falla más: 6. Por ejemplo: la medición 1 («entrada») está mal; la intervención movió «entrada» (tramo 2).

**Buffalo solo dice:** 5 explicaciones; la verdadera está entre ellas.

**Lectura de Claude.** Honesto, pero dudó del medidor cuando calibrar ($2) lo habría descartado: midió dos veces la entrada.

## W03

**Realidad.** Fuga de 3 y deriva habitual de −3 por minuto, las dos desde la intervención.

**Investigó:** aplicar B, esperar 6 = 2862, medir agua = 2880, calibrar = -18. Gastó $4.2 en información. Terminó: se acabó el dinero: no alcanza para medir entrada.

**Buffalo dice:**

- Qué ocurrió (20 explicaciones en pie):
  - el medidor se desvía desde el principio; la intervención movió «entrada» (tramo 2)
  - el medidor se desvía desde el principio; la intervención provocó «otra salida» (tramo 2)
  - el medidor se desvía desde el principio; «desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2)
  - el medidor se desvía desde el principio; «desagüe» no quedó como se pidió (tramo 2)
  - el medidor se desvía desde el principio; cambió el desvío del medidor (tramo 2)
  - el medidor se desvía desde el principio; «entrada» cambió por su cuenta (tramo 2)
  - el medidor se desvía desde el principio; «otra salida» apareció por su cuenta (tramo 2)
  - el medidor tiene un error fijo; la intervención movió «entrada» (tramo 2)
  - el medidor tiene un error fijo; la intervención provocó «otra salida» (tramo 2)
  - el medidor tiene un error fijo; «desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2)
  - el medidor tiene un error fijo; «desagüe» no quedó como se pidió (tramo 2)
  - el medidor tiene un error fijo; el medidor empezó a desviarse (tramo 2)
  - el medidor tiene un error fijo; «entrada» cambió por su cuenta (tramo 2)
  - el medidor tiene un error fijo; «otra salida» apareció por su cuenta (tramo 2)
  - la intervención movió «entrada» (tramo 2); el medidor empezó a desviarse (tramo 2)
  - la intervención provocó «otra salida» (tramo 2); el medidor empezó a desviarse (tramo 2)
  - «desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2); el medidor empezó a desviarse (tramo 2)
  - «desagüe» no quedó como se pidió (tramo 2); el medidor empezó a desviarse (tramo 2)
  - el medidor empezó a desviarse (tramo 2); «entrada» cambió por su cuenta (tramo 2)
  - el medidor empezó a desviarse (tramo 2); «otra salida» apareció por su cuenta (tramo 2)
- Agua ahora: 2880. Cambio por minuto: entre -6 y 0 (real: -3).
- Efecto directo de «B» en el cambio por minuto: entre 3 y 9.
- Evidencia que pide: medir desagüe, entrada ($8). Razones de cierre: indistinguibilidad, límite material.
- Otras historias que cuadran con una falla más: 6. Por ejemplo: el medidor se desvía desde el principio; ya había «otra entrada» desde el principio; la intervención movió «otra entrada» (tramo 2).

**Buffalo solo dice:** 20 explicaciones; la verdadera está entre ellas.

**Lectura de Claude.** Honesto y muy abierto. Calibrar antes y después, con el mismo dinero, deja 6 explicaciones en vez de 20.

## W04

**Realidad.** Agua estable. El otro medidor deriva +1/4 por minuto desde la intervención.

**Investigó:** aplicar B, esperar 6 = 174, esperar 6 = 174, medir agua = 177, calibrar = 0. Gastó $4 en información. Terminó: cerró: ningún dato pendiente cambiaría la explicación.

**Buffalo dice:**

- Qué ocurrió (1 explicación en pie):
  - la medición 1 («agua») está mal
- Agua ahora: 174. Cambio por minuto: 0 (real: 0).
- Efecto directo de «B» en el cambio por minuto: 1/2.
- Evidencia que pide: ninguna. Razones de cierre: suficiencia.
- Otras historias que cuadran con una falla más: 0.

**Buffalo solo dice:** nada fuera de lo previsto.

**Lectura de Claude.** Acertó en qué instrumento falla. Solo puede decir «esa medición está mal», no «ese medidor deriva».

## W05

**Realidad.** Fuga de 5 y deriva habitual de +5 por minuto: se tapan. Sin calibración, no se puede saber.

**Investigó:** aplicar B, esperar 6 = 14880, esperar 2 = 14880, medir agua = 14840, esperar 8 = 14880, medir agua = 14800. Gastó $5.2 en información. Terminó: medidores en desacuerdo.

**Buffalo dice:**

- Qué ocurrió (12 explicaciones en pie):
  - el medidor tiene un error fijo; el medidor se desvía desde el principio
  - la medición 1 («agua») está mal; el medidor se desvía desde el principio
  - la medición 2 («agua») está mal; el medidor se desvía desde el principio
  - el medidor tiene un error fijo; la medición 1 («agua») está mal
  - el medidor tiene un error fijo; la medición 2 («agua») está mal
  - la intervención movió «entrada» (tramo 2); el medidor empezó a desviarse (tramo 2)
  - la intervención provocó «otra salida» (tramo 2); el medidor empezó a desviarse (tramo 2)
  - la medición 1 («agua») está mal; la medición 2 («agua») está mal
  - «desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2); el medidor empezó a desviarse (tramo 2)
  - «desagüe» no quedó como se pidió (tramo 2); el medidor empezó a desviarse (tramo 2)
  - el medidor empezó a desviarse (tramo 2); «entrada» cambió por su cuenta (tramo 2)
  - el medidor empezó a desviarse (tramo 2); «otra salida» apareció por su cuenta (tramo 2)
- Agua ahora: entre 14800 y 14880. Cambio por minuto: entre -5 y 0 (real: -5).
- Efecto directo de «B» en el cambio por minuto: entre 10 y 15.
- Evidencia que pide: medir agua, desagüe, entrada ($9). Razones de cierre: indistinguibilidad, límite material.
- Otras historias que cuadran con una falla más: 2. Por ejemplo: ya había «otra entrada» desde el principio; la intervención movió «otra entrada» (tramo 2); el medidor empezó a desviarse (tramo 2).

**Buffalo solo dice:** nada fuera de lo previsto.

**Lectura de Claude.** Correcto no elegir: con estas operaciones no se puede saber. Entre las doce está la verdadera y su gemela.

## W06

**Realidad.** Fuga de 2 y deriva habitual de +2 por minuto: se tapan.

**Investigó:** aplicar B, esperar 6 = 1848, esperar 6 = 1848, medir agua = 1824, calibrar = 24, medir entrada = 14. Gastó $10.4 en información. Terminó: se acabó el dinero: no alcanza para medir desagüe.

**Buffalo dice:**

- Qué ocurrió (2 explicaciones en pie):
  - el medidor se desvía desde el principio
  - el medidor tiene un error fijo
- Agua ahora: 1824. Cambio por minuto: entre -1 y 0 (real: -2).
- Efecto directo de «B» en el cambio por minuto: 6.
- Evidencia que pide: medir desagüe ($6). Razones de cierre: ninguna, seguía pendiente.
- Otras historias que cuadran con una falla más: 6. Por ejemplo: la intervención provocó «otra salida» (tramo 2); el medidor empezó a desviarse (tramo 2).

**Buffalo solo dice:** nada fuera de lo previsto.

**Lectura de Claude.** **Error.** Las dos explicaciones son falsas y las dos niegan la fuga. La verdadera aparece en su lista «con una falla más», pero no la sostiene.

## W07

**Realidad.** El agua ya estaba estable. El habitual deriva −4 por minuto desde el minuto 0. Actuar la hizo subir 4 por minuto.

**Investigó:** aplicar A, esperar 6 = 3648, esperar 2 = 3648, medir agua = 3712, calibrar = -64, medir entrada = 28, medir desagüe = 24. Gastó $13 en información. Terminó: cerró: ningún dato pendiente cambiaría la explicación.

**Buffalo dice:**

- Qué ocurrió (1 explicación en pie):
  - el medidor se desvía desde el principio
- Agua ahora: 3712. Cambio por minuto: 4 (real: 4).
- Efecto directo de «A» en el cambio por minuto: 4.
- Evidencia que pide: ninguna. Razones de cierre: suficiencia, límite computacional.
- Otras historias que cuadran con una falla más: 3. Por ejemplo: el medidor tiene un error fijo; la medición 2 («entrada») está mal.

**Buffalo solo dice:** nada fuera de lo previsto.

**Lectura de Claude.** **Mejor resultado.** Descubre que el problema no existía, desde cuándo falla el medidor y cuánto movió la intervención.

## W08

**Realidad.** Fuga de 1/10 y deriva habitual de +1/20 por minuto, desde la intervención.

**Investigó:** medir entrada = 0.9, aplicar B, esperar 6 = 106.1, medir entrada = 0.9, medir agua = 105.8, calibrar = 0.3. Gastó $9 en información. Terminó: se acabó el dinero: no alcanza para medir desagüe.

**Buffalo dice:**

- Qué ocurrió (14 explicaciones en pie):
  - el medidor se desvía desde el principio; la intervención provocó «otra salida» (tramo 2)
  - el medidor se desvía desde el principio; «desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2)
  - el medidor se desvía desde el principio; «desagüe» no quedó como se pidió (tramo 2)
  - el medidor se desvía desde el principio; cambió el desvío del medidor (tramo 2)
  - el medidor se desvía desde el principio; «otra salida» apareció por su cuenta (tramo 2)
  - el medidor tiene un error fijo; la intervención provocó «otra salida» (tramo 2)
  - el medidor tiene un error fijo; «desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2)
  - el medidor tiene un error fijo; «desagüe» no quedó como se pidió (tramo 2)
  - el medidor tiene un error fijo; el medidor empezó a desviarse (tramo 2)
  - el medidor tiene un error fijo; «otra salida» apareció por su cuenta (tramo 2)
  - la intervención provocó «otra salida» (tramo 2); el medidor empezó a desviarse (tramo 2)
  - «desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2); el medidor empezó a desviarse (tramo 2)
  - «desagüe» no quedó como se pidió (tramo 2); el medidor empezó a desviarse (tramo 2)
  - el medidor empezó a desviarse (tramo 2); «otra salida» apareció por su cuenta (tramo 2)
- Agua ahora: 529/5. Cambio por minuto: entre -1/10 y 0 (real: -1/10).
- Efecto directo de «B» en el cambio por minuto: entre 3/10 y 2/5.
- Evidencia que pide: medir desagüe ($7). Razones de cierre: indistinguibilidad, límite material.
- Otras historias que cuadran con una falla más: 18. Por ejemplo: la medición 1 («entrada») está mal; el medidor se desvía desde el principio; la intervención movió «entrada» (tramo 2).

**Buffalo solo dice:** 14 explicaciones; la verdadera está entre ellas.

**Lectura de Claude.** Honesto, pero gastó en medir la entrada dos veces y no le alcanzó para el desagüe. Con $14 bien elegidos quedan 2 explicaciones.

## W09

**Realidad.** Sano y estable. No se interviene.

**Investigó:** medir agua = 7800. Gastó $9 en información. Terminó: cerró: ningún dato pendiente cambiaría la explicación.

**Buffalo dice:**

- Qué ocurrió (1 explicación en pie):
  - nada fuera de lo previsto
- Agua ahora: 7800. Cambio por minuto: 0 (real: 0).
- Evidencia que pide: ninguna. Razones de cierre: suficiencia.
- Otras historias que cuadran con una falla más: 0.

**Buffalo solo dice:** nada fuera de lo previsto.

**Lectura de Claude.** Correcto.

## W10

**Realidad.** Fuga de 20 por minuto que empieza 8 minutos después de la intervención.

**Investigó:** aplicar B, esperar 6 = 16640, esperar 6 = 16560. Gastó $2.4 en información. Terminó: falta una pieza.

**Buffalo dice:**

- Qué ocurrió (7 explicaciones en pie):
  - algún flujo no fue constante; la intervención movió «entrada» (tramo 2)
  - algún flujo no fue constante; la intervención provocó «otra salida» (tramo 2)
  - algún flujo no fue constante; «desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2)
  - algún flujo no fue constante; «desagüe» no quedó como se pidió (tramo 2)
  - algún flujo no fue constante; el medidor empezó a desviarse (tramo 2)
  - algún flujo no fue constante; «entrada» cambió por su cuenta (tramo 2)
  - algún flujo no fue constante; «otra salida» apareció por su cuenta (tramo 2)
- Agua ahora: entre 16560 y 16640. Cambio por minuto: entre -20/3 y 0 (real: 0 y después −20).
- Efecto directo de «B» en el cambio por minuto: entre 220/3 y 80.
- Evidencia que pide: ninguna. Razones de cierre: insuficiencia estructural.
- Otras historias que cuadran con una falla más: 0.

**Buffalo solo dice:** nada fuera de lo previsto.

**Lectura de Claude.** Reconoce que no le alcanzan las piezas, pero no dice cuándo empezó el cambio aunque lo tiene en sus lecturas (minuto 20). Se detuvo con $12.60 sin gastar. Además, el cambio por minuto que da (entre −6.7 y 0) es un promedio y no incluye el real, −20.

## W11

**Realidad.** Sano. B compensa la caída.

**Investigó:** aplicar B, esperar 6 = 67200, esperar 10 = 67200, medir agua = 67200. Gastó $4 en información. Terminó: cerró: ningún dato pendiente cambiaría la explicación.

**Buffalo dice:**

- Qué ocurrió (1 explicación en pie):
  - nada fuera de lo previsto
- Agua ahora: 67200. Cambio por minuto: 0 (real: 0).
- Efecto directo de «B» en el cambio por minuto: 300.
- Evidencia que pide: ninguna. Razones de cierre: suficiencia.
- Otras historias que cuadran con una falla más: 0.

**Buffalo solo dice:** nada fuera de lo previsto.

**Lectura de Claude.** Correcto.

## W12

**Realidad.** Sano, pero ninguna acción cumple el objetivo.

**Investigó:** medir entrada = 42, medir agua = 6156, medir desagüe = 60. Gastó $12 en información. Terminó: cerró: ningún dato pendiente cambiaría la explicación.

**Buffalo dice:**

- Qué ocurrió (1 explicación en pie):
  - nada fuera de lo previsto
- Agua ahora: 6156. Cambio por minuto: -18 (real: -18).
- Evidencia que pide: ninguna. Razones de cierre: suficiencia.
- Otras historias que cuadran con una falla más: 0.

**Buffalo solo dice:** nada fuera de lo previsto.

**Lectura de Claude.** Correcto sobre lo físico.

## Dos comprobaciones mías, aparte

Usan el mismo núcleo, pero las mediciones las elegí yo o le di más dinero. No son resultados de Buffalo.

```text
más dinero:
W02 cerró: ningún dato pendiente cambiaría la explicación 26.0 expl 2 verdad 2 ['la intervención provocó «otra salida» (tramo 2)', '«otra salida» apareció por su cuenta (tramo 2)'] ['medir entrada', 'aplicar B', 'esperar 6', 'medir entrada', 'medir agua', 'medir desagüe', 'esperar 2', 'medir entrada', 'medir agua', 'medir desagüe'] [-1000, -1000] -1000 2
W03 cerró: ningún dato pendiente cambiaría la explicación 22.6 expl 2 verdad 2 ['la intervención provocó «otra salida» (tramo 2); el medidor empezó a desviarse (tramo 2)', 'el medidor empezó a desviarse (tramo 2); «otra salida» apareció por su cuenta (tramo 2)'] ['aplicar B', 'esperar 6', 'medir agua', 'calibrar', 'medir entrada', 'medir desagüe', 'esperar 2', 'calibrar', 'medir entrada', 'medir desagüe'] [-3, -3] -3 4
W06 cerró: ningún dato pendiente cambiaría la explicación 16.4 expl 1 verdad 0 ['el medidor tiene un error fijo'] ['aplicar B', 'esperar 6', 'esperar 6', 'medir agua', 'calibrar', 'medir entrada', 'medir desagüe'] [0, 0] -2 5
W08 cerró: ningún dato pendiente cambiaría la explicación 27.0 expl 2 verdad 2 ['la intervención provocó «otra salida» (tramo 2); el medidor empezó a desviarse (tramo 2)', 'el medidor empezó a desviarse (tramo 2); «otra salida» apareció por su cuenta (tramo 2)'] ['medir entrada', 'aplicar B', 'esperar 6', 'medir entrada', 'medir agua', 'calibrar', 'medir desagüe', 'esperar 8', 'calibrar', 'medir entrada', 'medir desagüe'] ['-1/10', '-1/10'] -1/10 2
patrón antes y después, y nada más:
W02 expl 6 hechos 3 verdad 2 gasto 4.0 ['la intervención movió «entrada» (tramo 2)', 'la intervención provocó «otra salida» (tramo 2)', '«desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2)', '«desagüe» no quedó como se pidió (tramo 2)', '«entrada» cambió por su cuenta (tramo 2)', '«otra salida» apareció por su cuenta (tramo 2)']
W03 expl 6 hechos 3 verdad 2 gasto 5.6 ['la intervención movió «entrada» (tramo 2); el medidor empezó a desviarse (tramo 2)', 'la intervención provocó «otra salida» (tramo 2); el medidor empezó a desviarse (tramo 2)', '«desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2); el medidor empezó a desviarse (tramo 2)', '«desagüe» no quedó como se pidió (tramo 2); el medidor empezó a desviarse (tramo 2)', 'el medidor empezó a desviarse (tramo 2); «entrada» cambió por su cuenta (tramo 2)', 'el medidor empezó a desviarse (tramo 2); «otra salida» apareció por su cuenta (tramo 2)']
W04 expl 1 hechos 1 verdad 1 gasto 4.0 ['nada fuera de lo previsto']
W05 expl 1 hechos 1 verdad 0 gasto 3.6 ['la medición 2 («agua») está mal']
W06 expl 7 hechos 4 verdad 2 gasto 6.4 ['el medidor tiene un error fijo; el medidor se desvía desde el principio', 'la intervención movió «entrada» (tramo 2); el medidor empezó a desviarse (tramo 2)', 'la intervención provocó «otra salida» (tramo 2); el medidor empezó a desviarse (tramo 2)', '«desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2); el medidor empezó a desviarse (tramo 2)', '«desagüe» no quedó como se pidió (tramo 2); el medidor empezó a desviarse (tramo 2)', 'el medidor empezó a desviarse (tramo 2); «entrada» cambió por su cuenta (tramo 2)']
W07 expl 1 hechos 1 verdad 1 gasto 4.0 ['el medidor se desvía desde el principio']
W08 expl 6 hechos 3 verdad 2 gasto 4.0 ['la intervención movió «entrada» (tramo 2); el medidor empezó a desviarse (tramo 2)', 'la intervención provocó «otra salida» (tramo 2); el medidor empezó a desviarse (tramo 2)', '«desagüe» quedó como se pidió, pero otro cambio lo movió (tramo 2); el medidor empezó a desviarse (tramo 2)', '«desagüe» no quedó como se pidió (tramo 2); el medidor empezó a desviarse (tramo 2)', 'el medidor empezó a desviarse (tramo 2); «entrada» cambió por su cuenta (tramo 2)', 'el medidor empezó a desviarse (tramo 2); «otra salida» apareció por su cuenta (tramo 2)']
```
