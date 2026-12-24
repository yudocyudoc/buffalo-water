# 05 · Explicador

La primera versión programada de lo aprendido. Va fuera del núcleo y no lo modifica.

- **Afirma** solo lo que se deduce dudando a la vez del medidor, de los ajustes y de los flujos.
- **Supone** las explicaciones con menos fallas, y las llama hipótesis.
- **Mide** el conjunto de operaciones más barato que dejaría contestada la siguiente pregunta, salga lo que salga. Esperar y calibrar cuentan como operaciones. No usa probabilidades.

Preguntas, en orden: qué hace el agua y qué error tiene el medidor; si hay una entrada o salida sin declarar; si persiste.

## Examen

300 mundos sorteados (semillas 1000 a 1299), corridos una vez con el código ya fijo (`codigo.sha256`). Nadie los eligió. En 253 se puede calibrar:

| ¿Qué hace el agua? | Acierta | No lo afirma | Falso |
| --- | ---: | ---: | ---: |
| Buffalo anterior | 164 | 79 | 10 |
| **Explicador, comprueba pronto** | **235** | 18 | **0** |
| Explicador, comprueba tarde | 208 | 45 | 0 |

| ¿Hay un flujo sin declarar? | Acierta | No lo afirma | Falso |
| --- | ---: | ---: | ---: |
| Buffalo anterior | 160 | 66 | 27 |
| **Explicador, comprueba pronto** | 63 | 190 | **0** |
| Explicador, comprueba tarde | 55 | 198 | 0 |

En la segunda pregunta acierta menos a propósito: si no midió los flujos, no lo afirma.

`romper.py` intenta engañar al evaluador: detecta las 49 afirmaciones alteradas de 49.

## Límites

- **El generador es del mismo autor** y sigue los supuestos del núcleo: lecturas exactas y flujos constantes, salvo cambios bruscos.
- **Todo depende del patrón.** Con uno defectuoso afirmó algo falso en 161 de 164 mundos.
- Sin patrón no afirma qué hace el agua: solo dice si los dos medidores coinciden.
- No dice quién provocó un cambio.
- En W10, comprobar pronto no deja dinero para decir de dónde viene el cambio.
