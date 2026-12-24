# 04 · ¿Bastaba con lo que ya sabíamos?

Antes de buscar más literatura, se aplicaron a mano los principios ya recuperados. El núcleo solo hizo las cuentas.

**Por qué falló W06.** Buffalo eligió qué medir comparando solo sus dos explicaciones más simples. Medir el desagüe ($6) nunca habría separado "error fijo" de la verdadera, porque ambas predicen 14. Esperar 2 minutos y volver a calibrar ($2.40) sí, pero no estaba en su menú.

| Mundo | Antes | Con los principios |
| --- | --- | --- |
| W06 | 2 explicaciones falsas | 2, con la verdadera |
| W08 | 14 | 2, con la verdadera |
| W10 | "algún flujo no fue constante" | 1, la verdadera, con la fecha del cambio |
| W03 | 20 | 6, con la verdadera |

Se cuentan las explicaciones con menos fallas; hay otras compatibles que piden más.

**Las reglas fijadas de antemano fallaron en W08** (`a_mano.py`): midieron la entrada cinco veces y perdieron la explicación verdadera. Las otras dos variantes se escribieron ya con la falla vista, así que no validan nada. Enseñaron tres cosas:

1. Conservar las explicaciones mínimas tampoco basta: una corta puede esconder otra más larga que la contiene.
2. Preferir la más simple sirve al final, después de comprobar el medidor, no al principio.
3. Primero hay que saber qué hace el agua, y después por qué.

`plan_conjunto.py` es la alternativa que encontró GPT para W06: esperar solo 2 minutos y medir juntos los dos flujos, por $14.40.
