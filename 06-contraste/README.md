# 06 · Contraste

¿El explicador de la etapa 05 explica, o basta con calibrar y restar? Mismos mundos, misma bolsa, mismo evaluador. No modifica nada de las etapas anteriores.

**Restar y vigilar** usa la misma acción que eligió el explicador: calibra, actúa, espera 2 minutos, calibra y resta. Si alcanza, mide los dos flujos. Después mira el medidor hasta el horizonte y vuelve a restar si cambia la pendiente. No busca explicaciones ni elige qué medir.

| 253 mundos (semillas 1000 a 1299) | Qué hace el agua: acierta / calla / falso | Flujo sin declarar: acierta / calla / falso |
| --- | --- | --- |
| Explicador | 235 / 18 / 0 | 63 / 190 / 0 |
| **Restar y vigilar** | 236 / 17 / 0 | 108 / 145 / 0 |
| Regla de la etapa 02 | 184 / 69 / 0 | no lo pregunta |

En 1,000 semillas nuevas (879 mundos): 815 contra 825 en la primera pregunta y 242 contra 394 en la segunda, sin falsos en ninguno de los dos.

**Los 190 silencios:** en 0 se deducía con lo ya medido, en 63 alcanzaba la bolsa con otra elección y en 127 no alcanzaba. En 10 de los 63 ya lo había afirmado antes de que algo cambiara.

**Lo que esto sostiene:** el explicador no afirma de más. **Lo que no sostiene:** que explique mejor que una resta. Nombrar la causa todavía no se ha examinado.

```powershell
python reproducir.py usar contraste.py 1000 300 salida.json      # los mundos del examen
python reproducir.py usar contraste.py 20000 1000 salida.json    # los mundos nuevos
```

## Límites

- «Restar y vigilar» se escribió después de ver el examen de la etapa 05. Por eso se repitió en semillas nuevas, sin cambiarla.
- «No alcanzaba» supone dudar de todo, como hace el explicador. La búsqueda de lo mínimo cubre una acción, hasta cinco compras y esperas de hasta 4 minutos.
- Los mundos salen del mismo generador, así que comparten sus supuestos.
