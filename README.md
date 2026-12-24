# Buffalo y el agua

¿Puede un programa investigar? Buffalo lo intenta con el problema más pequeño que se deja comprobar: un recipiente con una entrada, un desagüe y un medidor que puede mentir. Puede haber fugas, y el medidor puede taparlas justo.

Aquí está toda la historia, con lo que falló incluido.

## Cómo ha evolucionado

| Etapa | Pregunta | Qué salió |
| --- | --- | --- |
| [01 Sonda](01-sonda) | ¿Qué hace sin que nadie le diga el siguiente paso? | Cierra en falso cuando dos fallas se tapan |
| [02 Examen para actuar](02-examen-para-actuar) | ¿Qué debe comprobar antes de actuar? | Una regla sencilla le gana: 10 de 12 contra 8 |
| [03 Explicar](03-explicar) | ¿Averigua qué pasó? | 6 de 12 exactas, pero en W06 queda seguro de algo falso |
| [04 Principios a mano](04-principios-a-mano) | ¿Bastaba con lo que ya sabíamos? | Sí para W06. Las reglas fijadas de antemano fallaron en W08 |
| [05 Explicador](05-explicador) | ¿Funciona ya programado, en mundos que nadie eligió? | 0 afirmaciones falsas en 300 mundos; el anterior, en 37 |

**Lo aprendido hasta hoy:** separar lo que se **afirma**, lo que se **supone** y lo que conviene **medir**. La explicación más simple es una hipótesis de trabajo, no una conclusión.

**El punto más débil hoy:** todo depende de que el patrón para calibrar sea correcto. Además, el generador de mundos comparte los supuestos del programa, y no se ha probado con ruido.

## Compruébalo

Solo hace falta Python 3.11 o posterior.

```powershell
git clone https://github.com/yudocyudoc/buffalo-water.git
cd buffalo-water
python reproducir.py            # lo rápido: 17 comprobaciones en unos minutos
python reproducir.py todo       # todo, cerca de una hora
```

Cada prueba se repite en una carpeta temporal y se compara con los resultados guardados. Para probar algo por tu cuenta:

```powershell
python reproducir.py usar explicador.py mundos_e1.py pronto W06
python reproducir.py usar evaluar.py 5000 200 salida.json pronto     # 200 mundos que nadie ha visto
```

## Cómo está organizado

- `prototipos/` es el núcleo de Buffalo, copiado sin cambios de [buffalo-lab](https://github.com/yudocyudoc/buffalo-lab). Ninguna prueba lo modifica.
- Cada etapa tiene su pregunta, su código, sus resultados y lo que salió mal.
- Las etapas 01 a 05 se hicieron el 23 de diciembre de 2026 y se subieron juntas después, un paso por commit. La fecha de los commits es la de la subida.

## Quién hizo qué

[yudocyudoc](https://github.com/yudocyudoc) dirige y decide. Claude escribió el código, los mundos de desarrollo y los textos. GPT auditó, preparó los doce mundos del examen con su clave y encontró varios de los errores que aquí se cuentan.
