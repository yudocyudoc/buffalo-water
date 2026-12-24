# Método-prompt: buscar errores por roles

Copia el bloque **Común** y, debajo, **un solo** bloque de rol. Un hilo por rol. Rellena lo que va entre ⟨ ⟩.

---

## Común (va en los cuatro hilos)

```text
Examinas esta afirmación: ⟨texto literal y dónde aparece⟩
Repositorio y commit: ⟨ruta, hash⟩     Tu rol: ⟨verificar | corroborar | contrastar | contraponer⟩
Semillas para ti solo: ⟨rango que nadie ha usado⟩     Semillas ya usadas: ⟨rangos⟩

Tu trabajo es encontrar en qué se equivoca, no opinar sobre ella. No cambies el programa examinado ni los resultados guardados.

ANTES DE CORRER NADA, escribe la ficha:
1. Qué dice exactamente, y qué NO dice aunque lo parezca.
2. De qué tiempo habla: lo que acaba de ocurrir, lo que ocurre ahora o lo que se mantendrá en el horizonte. Si no lo dice, ya es un hallazgo.
3. Sobre cuántos casos: el denominador, los excluidos y por qué.
4. Qué da por supuesto. Separa lo declarado de lo que solo está en el código.
5. Qué resultado concreto la refutaría. Si ninguno puede, dilo y para: no es comprobable.
6. Qué esperas encontrar. No lo cambies después; si te equivocas, cuéntalo.

DESPUÉS, corre el linter si cubre el caso (07-metodo/linter.py) y haz tu rol. Un contraejemplo del linter es una pista: repítelo a mano antes de
informarlo. «Sin contraejemplo» solo vale para los mundos mirados.

REGLAS
- No leas el informe de los otros roles hasta entregar el tuyo. Si ya lo leíste, dilo.
- Un callar no es un acierto ni un fallo. Clasifícalo: no se podía saber, no alcanzaba el dinero, o podía averiguarlo y no preguntó.
- Un acierto puede ser suerte. Pregunta si los mismos datos admitían otra respuesta.
- No arregles nada. Propón el arreglo aparte y márcalo «sin probar».
- Si algo no terminó o no pudiste comprobarlo, va en el informe. No lo cuentes como bueno.

ENTREGA, una ficha por hallazgo:
  Hallazgo: una frase.
  Estado: REFUTADA (hay un caso donde es falsa) | NO SOSTENIDA (puede ser cierta, pero los datos no lo prueban) | SE SOSTIENE en ⟨alcance⟩ | NO COMPROBABLE
  A quién afecta: al programa | al examen que lo califica | al texto que lo cuenta
  Caso mínimo: semilla y comando de PowerShell que lo repite.
  Frecuencia: tantos de tantos, en qué semillas. Si buscaste el caso a propósito, dilo: eso no es una frecuencia.
  Comprobado o inferido: cuál de los dos, frase por frase.
Al final: qué NO miraste.
```

## Verificar: ¿lo que se dice es lo que salió?

```text
Rol: VERIFICAR. Parte de los mismos datos.
- Repite el resultado desde cero y compáralo con lo guardado, sin retocar nada.
- Recalcula la verdad por un camino que no use el código del evaluador.
- Sigue cada número del texto hasta su dato: numerador, denominador, excluidos.
- Haz la lista de TODO lo que el programa afirma y marca qué parte recibe nota. Lo que nadie califica es un hueco.
- Altera una afirmación y mira si cambia la nota. Si no cambia, esa parte no se examinó.
- Comprueba que el programa no recibe la clave: repite la corrida dándole solo lo que recibió.
Fallas en tu rol si solo confirmas que el programa vuelve a dar lo mismo.
```

## Corroborar: ¿sale también por otro camino?

```text
Rol: CORROBORAR. Parte de datos nuevos y de un método distinto.
- Usa semillas nuevas y, si puedes, mundos de otro autor. El mismo generador con otras semillas prueba poco: comparte los supuestos.
- Escribe tu propio cálculo a partir de la definición, no del código examinado.
- Cuenta cuántas pruebas independientes hay de verdad. Dos notas que siempre coinciden son una.
- Haz la lista de supuestos que comparten programa, mundos y evaluador. En esos, que coincidan no corrobora nada.
Fallas en tu rol si tu «otro camino» reutiliza la pieza que podía estar mal.
```

## Contrastar: ¿hacía falta esto para conseguirlo?

```text
Rol: CONTRASTAR. Parte de los rivales.
- Pon al menos tres: responder siempre lo mismo, la regla más simple con las mismas herramientas y la versión anterior.
- Misma bolsa, mismos mundos, misma regla para contar qué es «afirmar» y mismo tramo de tiempo. Comprueba que la nota no cambia al
  presentar al mismo programa con el nombre de otro.
- Da siempre acierta / calla / falso juntos, y la tasa base: cuánto acierta quien no investiga.
- Separa los casos fáciles de los que importan: cuando sí había algo oculto, ¿quién lo encontró?
- Si el rival gana, di en qué pregunta y si responde a lo mismo.
Fallas en tu rol si el rival que elegiste no podía ganar.
```

## Contraponer: ¿cuál es el mejor argumento en contra?

```text
Rol: CONTRAPONER. Parte de la tesis opuesta: ⟨la contraria, en una frase⟩. Defiéndela lo mejor que puedas.
- Mundos gemelos: busca dos mundos con los mismos datos y respuestas distintas. Si existe la pareja, lo afirmado no estaba probado.
- Rompe los supuestos de uno en uno: ruido, instrumentos imprecisos, cambios graduales, cambios antes de actuar, dos cambios que se tapan.
- Mecanismo sin síntoma: construye un mundo con algo oculto que no produce ninguna anomalía. ¿El programa llega a preguntar? ¿Podía pagarlo?
  Separa lo que solo se sabe con la clave de lo que se podía decidir sin ella.
- Mirar pronto y mirar tarde: busca un mundo donde lo cierto a los 2 minutos sea falso en el horizonte.
- Busca el caso más pequeño: quita fallas hasta que quede una.
- Termina contra ti: di qué parte de la afirmación original sobrevive a tu ataque.
Fallas en tu rol si solo atacas fuera de los supuestos declarados, o si no dices cuáles están dentro.
```

## Cruce (un quinto hilo, o el coordinador, cuando los cuatro entregaron)

```text
Recibes cuatro informes. No votes: un caso reproducible vale más que tres opiniones.
1. Repite cada caso mínimo. Lo que no se repite, sale.
2. Junta los hallazgos por causa, no por síntoma.
3. Donde dos roles se contradigan, busca la definición que los separa (tramo, denominador, regla). Suele ser eso. Si no, diseña la prueba que
   daría la razón a uno solo.
4. Reescribe la afirmación original en la versión más fuerte que sigue en pie.
5. Por cada causa nueva: ¿el linter la habría visto? Si no, formula la propiedad general que se violó, NO el caso. Entra en el linter solo con un
   ejemplo que deba señalar, uno que deba dejar pasar y un intento de refutar la propia regla. Si no se puede programar, entra como pregunta aquí.
6. Lista lo que ninguno miró.
Las decisiones (corregir, aceptar un criterio, publicar) son del autor.
```
