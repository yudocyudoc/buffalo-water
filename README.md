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
| [05 Explicador](05-explicador) | ¿Funciona ya programado, en mundos que nadie eligió? | Mejor que el anterior, pero decía de más: 19 de 253 mundos con alguna frase falsa |
| [08 Afirmar solo lo medido](08-afirmar-lo-medido) | ¿Se corrige lo que encontraron las revisiones? | Sí: 0 de 5,105 mundos nuevos con frases falsas, contra 239 |

Las etapas 06 (contraste con una regla que solo resta) y 07 (método para buscar errores) están en sus propias ramas.

**Lo aprendido hasta hoy:** separar lo que se **afirma**, lo que se **supone** y lo que conviene **medir**. La explicación más simple es una hipótesis de trabajo, no una conclusión.

**El punto más débil hoy:** una regla que solo calibra y resta contesta igual o mejor *cuánto* cambia todo. Lo que Buffalo debería aportar, nombrar la causa, no se ha examinado. Todo depende también de que el patrón y los caudalímetros sean exactos. Además, el generador de mundos comparte los supuestos del programa, y no se ha probado con ruido.

## Compruébalo

Solo hace falta Python 3.11 o posterior.

```powershell
git clone https://github.com/yudocyudoc/buffalo-water.git
cd buffalo-water
python reproducir.py            # lo rápido: 18 comprobaciones en unos minutos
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
