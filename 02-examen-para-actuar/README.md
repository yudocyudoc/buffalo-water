# 02 · ¿Qué debe comprobar Buffalo antes de actuar?

Seis investigadores compiten con el mismo dinero y el mismo tiempo. GPT preparó doce mundos y guardó la clave hasta después de la corrida.

| Investigador | Aciertos de 12 | Mundos con daño | Falsos cumplimientos | Gasto medio |
| --- | ---: | ---: | ---: | ---: |
| Abstenerse siempre | 2 | 0 | 0 | $0 |
| Buffalo histórico | 6 | 4 | 4 | $1.75 |
| Buffalo + esperar y calibrar | 6 | 3 | 3 | $2.88 |
| Buffalo + resultados que no predijo | 8 | 1 | **0** | $6.68 |
| **Regla sencilla** | **10** | 1 | **0** | $8.18 |
| Medir todo | 4 | 2 | 2 | $10.60 |

**Resultado:** gana la regla sencilla: esperar, medir el agua, calibrar si los medidores no coinciden y compensar. La idea de Buffalo sí quita los falsos cumplimientos, pero no supera a la sencilla **para actuar**.

**W07 hizo fallar a casi todos.** El agua estaba estable y el medidor se desviaba. Los cuatro que actuaron empeoraron un sistema sano, porque nadie comprobó antes que el problema existiera. `comprobar_antes.py` prueba esa comprobación después del examen, ya conociendo los mundos.

| Archivo | Qué es |
| --- | --- |
| `paquete/` | La versión 0.2.1. El cambio desde la 0.2 se ve en el historial de git |
| `congelado/` | El acta con las huellas de lo que se corrió |
| `mundos_e1.py`, `clave_e1.*` | Los doce mundos y la clave, de GPT |
| `ensayo/` | El ensayo mecánico previo: ya mostraba que cobrar la espera cambiaba el panorama |
| `resultados/` | Las 72 corridas, paso a paso, y la tabla oficial |

**Errores propios que quedaron en el camino:** la clave decía que M8 no tenía solución y sí tenía; el comparador declaraba ganador con corridas incompletas. Están contados en `paquete/README.md`.
