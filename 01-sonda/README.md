# 01 · ¿Qué hace Buffalo si nadie le dice qué paso sigue?

Hasta aquí Buffalo respondía casos con guion. Un bucle externo le preguntó qué falta y obedeció, en ocho recipientes (M1 a M8).

| Mundo | Cómo cerró al actuar | ¿El agua quedó estable? |
| --- | --- | --- |
| M1 funciona, M2 deriva, M3 y M4 fuga | suficiencia | Sí |
| **M5 deriva y fuga se tapan** | **suficiencia** | **No, siguió bajando** |
| M6 deriva y fuga se suman | ninguna acción asegurada | No |
| **M7 fuga tardía** | **suficiencia** | **No, siguió bajando** |
| M8 fuga según el nivel | falta una pieza | No |

**Resultado:** Buffalo cierra en falso. Solo considera los resultados que predicen sus propias explicaciones. Medirlo todo no lo arregló en M5: culpó a la medición buena.

**Límite de cálculo.** Dos de las 32 investigaciones (explicar M3) no terminaron en 240 segundos. Al repetirlas después sí terminaron, casi en el límite, sin llegar a una sola explicación: "indistinguibilidad". Se conserva el resultado original; `reproducir.py` no compara esas dos si alguna corrida topa con el límite.

**De aquí salieron:**

- `revision_como_se_investiga.md`: qué dice la literatura. `heuristicas_kekada.md`: qué aporta KEKADA.
- `alarma.py`, `cierre_blindado.py`, `regla_sencilla.py`, `e1_factible.py`: primeros arreglos, por fuera.
- `gemelos.py`: dos mundos que ninguna medición separa sin un patrón.
- `SPEC-E1-v0.1.md`: la primera especificación del examen.

**Lo que estaba mal:** `e1_factible.py` podía gastar más de lo permitido, `gemelos.py` dejaba pasar cuatro minutos en cada operación y `regla_sencilla.py` suponía el volumen inicial. GPT lo encontró. Se conservan sin corregir; las correcciones están en la etapa 02.
