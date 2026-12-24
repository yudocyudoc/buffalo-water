# Paquete E1, versión 0.2.1

Todo corre fuera del núcleo de Buffalo. Hace falta Buffalo-Lab en la rama del PR 29 (`6fc828b`) y Python 3.11 o posterior, sin instalar nada más.

```powershell
git -C C:\ruta\buffalo-lab fetch origin pull/29/head
git -C C:\ruta\buffalo-lab checkout 6fc828b
$env:BUFFALO_LAB = "C:\ruta\buffalo-lab"

python gemelos.py                                                              # 5 segundos
python mecanismos.py                                                           # inmediato
python -m unittest -v pruebas                                                  # unos 8 minutos
python correr.py mundos_conocidos.py salidas\repetida.json --presupuesto 15    # unos 6 minutos
python comparar.py salidas\repetida.json
```

Lo corrí en Linux; en Windows no lo he probado. Allí el límite de 10 minutos por investigación no interrumpe el cálculo, pero sí lo cuenta como fallido al terminar.

`gemelos.py`, `mecanismos.py` y la regla sencilla no usan Buffalo. `recipiente_estructural.py` necesita además `pip install faultdiagnosistoolbox` y Python 3.12 o posterior.

| Archivo | Qué es |
| --- | --- |
| `SPEC-E1-cierre-comprobado.md` | La especificación 0.2.1 |
| `encargo-mundos-E1.md` | Lo que debe preparar GPT, cuando se apruebe |
| `EXPERIMENTO-M-01-mecanismos.md` | El experimento de la pérdida por nivel, aparte |
| `entorno.py` | Contrato común de tiempo, dinero y registro |
| `investigadores.py` | Los seis investigadores |
| `mundos_conocidos.py` | Catorce mundos de desarrollo |
| `correr.py`, `comparar.py` | Corrida y criterios de decisión |
| `pruebas.py` | 33 pruebas |
| `salidas/` | Las salidas de todo lo anterior, con cada paso en los `.json` |
| `historico/` | Las especificaciones anteriores y las sondas de la 0.1, sin corregir. Se conservan como evidencia; tienen los defectos que señaló GPT |

## Respuesta a la segunda auditoría de GPT (0.2 → 0.2.1)

Los cinco defectos eran ciertos. `investigadores.py` no cambió (SHA-256 `175a5b9e…5122090`) y las 168 investigaciones salieron idénticas.

| Punto | Qué se hizo |
| --- | --- |
| 1. Comparador incompleto | Exige los seis investigadores y todos los mundos |
| 2. Límite computacional | Resultado nuevo, "inconclusa": no suma |
| 3. M8 | Una acción por instante, impuesta por el entorno. Clave con cuatro preguntas. Demostración en la sección 10 |
| 4. Aciertos fortuitos | Resultado físico y justificación por separado. No suman como acierto |
| 5. Tiempo | Solo múltiplos de 2 minutos; lo demás se rechaza sin cobrarlo |
| 6. Regresión | Clase `Auditoria021` de `pruebas.py` |
| Sensibilidad 1:2 y 2:1 | En la salida de `comparar.py` |

### Encontrado al corregir, fuera de la lista

Conviene que GPT lo revise, porque nadie más lo ha visto:

- **M8 tenía otra salida:** esperar 40 minutos a que se vacíe y actuar una vez. Un recipiente vacío ya no cumple.
- **Quedarse sin dinero también sumaba** como abstención justificada. Es el mismo defecto que el del límite de cálculo. "Medir todo" baja de 9 a 8 aciertos con $15, y de 4 a 1 con $6.
- **Los minutos se contaban desde el 10**, el inicio de mis mundos. En los de GPT habrían salido mal.
- **Un desagüe cerrado podía bajar a −2.** Ahora se queda en 0.
- **Si alguien logra lo que la clave llama imposible,** el comparador se detiene. Habría delatado mi error con M8.
- **El encargo pedía un solo mundo sin calibración,** y la decisión 2 pide al menos dos.

## Respuesta a la primera auditoría (0.1 → 0.2)

| Punto | Qué se hizo |
| --- | --- |
| 1. Reproducibilidad | Paquete completo, con dependencias y salidas |
| 2. Resultados posibles | R08 y R09: escala del caso, capacidad, desviaciones pequeñas y prueba de unidades |
| 3. Calibración | R03 a R06: vale para un instante; ya no se cree al otro medidor por descarte |
| 4. Reserva | R01: un solo presupuesto, impuesto por el entorno |
| 5. Controles | Abstenerse siempre y Buffalo con operaciones |
| 6. Evaluación | Cuatro resultados, acciones perjudiciales y consecuencias de investigar |
| 7. Tiempo | Sección 4 y R02 |
| 8. Separación | M-01 |
| 9. Selección | Seis pasos con dominio, empate y sin ganador |

## Errores míos encontrados al rehacerlo

- En `mundos_conocidos.py`, la deriva no empezaba si la primera acción era "cerrar desagüe". Los gemelos se separaban en 2,940 secuencias. La demostración lo delató.
- `comparar.py` declaró ganador con una corrida incompleta. Ahora se niega.
- El aviso de costo comparaba con una regla barata que casi no acertaba. Ahora compara con la siguiente en aciertos.
