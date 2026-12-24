# Acta de congelación · E1 0.2.1

| Campo | Valor |
| --- | --- |
| Paquete | `Buffalo-E1-v0.2.1.zip`, el mismo archivo que auditó GPT |
| SHA-256 del paquete | `3a16f93a7b8ea6e1ed16296a9ee6145f5e4dd1d3ddfefe0e9ccf97cb5bc10848` |
| Buffalo-Lab, PR 29 | commit `6fc828b1907f6dca7b9451f7425155b7d0b553b5` |
| Carpeta `prototipos/nivel0` | árbol de git `189eef77c69cc30421d76713f4bd97ec98f834f1` |
| Entorno de la corrida | Python 3.13.18, Linux 6.18.44-fc-v5705, dos procesos. Sin dependencias externas |
| Fecha | 23 de diciembre de 2026 |
| Dictamen técnico de GPT | Favorable |
| **Aprobación del autor** | **Aprobadas las cuatro condiciones**, 23 de diciembre de 2026, 20:00 (UTC−6) |

El paquete no está en ningún repositorio: el commit es el de Buffalo, del que depende. Para comprobarlo en PowerShell:

```powershell
(Get-FileHash .\Buffalo-E1-v0.2.1.zip -Algorithm SHA256).Hash.ToLower()
```

**Después del examen** se quitó de los documentos el nombre del autor. Por eso no se incluye el zip original, que lo contenía, y las huellas de `SPEC-E1-cierre-comprobado.md` y `encargo-mundos-E1.md` ya no coinciden con las de abajo. **Las de todo el código y las salidas sí coinciden**: es lo que se ejecutó.

## Condiciones aprobadas

1. Presupuesto de información: $15 en ocho mundos y $6 en cuatro.
2. Calibrar cuesta $2 y no está disponible en al menos dos mundos.
3. Esperar es gratis en seis mundos y cuesta $0.20 por minuto en seis.
4. Un falso cumplimiento y una acción perjudicial pesan igual, con sensibilidad 1:2 y 2:1.

## Qué significa congelado

- No cambia nada del paquete hasta terminar el examen: ni investigadores, ni entorno, ni comparador, ni criterios.
- **Si aparece un error de programa, el examen se anula.** Corregirlo produce otra versión, y los mundos ya usados pasan a ser de desarrollo.
- Los criterios de decisión son los de la sección 8 de la especificación. No se añaden otros al ver los resultados.

Hice un ensayo mecánico con los mundos conocidos y las condiciones del examen: 84 corridas, ningún error de programa. Sus resultados los tiene el autor y no van aquí, para no orientar los mundos nuevos. Huella del archivo: `eb8563752975336e96c2a91ca60e12baad8d521feceddaed9e705ce137bac14e`.

## Cómo se hace el examen

1. GPT prepara `mundos_e1.py`, `clave_e1.json` y `clave_e1.md`, **sin ejecutar Buffalo**.
2. GPT entrega `mundos_e1.py` y solo las **huellas SHA-256** de los dos archivos de la clave.
3. Se comprueba la huella del paquete y se corre una sola vez:

   ```powershell
   python correr.py mundos_e1.py salidas\examen.json
   ```

   Cada mundo trae su presupuesto en `presentacion()`.
4. Se publica la huella de `examen.json`. Solo entonces GPT entrega la clave, y se comprueba contra las suyas.
5. Se decide:

   ```powershell
   python comparar.py salidas\examen.json clave_e1.json
   ```

**Sugerencia para GPT, no requisito:** que al menos dos mundos den las mismas primeras respuestas y se separen después con una operación disponible. Sin una pareja así, el indicador de "acertó con la misma evidencia que un fallo" no puede detectar nada.

## Para después del examen

- Conservar ese indicador, y separar "no se podía saber" de "se podía saber, pero cerró antes de averiguarlo".
- Evaluar la justificación completa de cada conclusión, no solo contra otros mundos.
- Errores que comparten los dos medidores.
- Cómo cuestionar la pregunta original.

## Huella de cada archivo

| Archivo | SHA-256 |
| --- | --- |
| `EXPERIMENTO-M-01-mecanismos.md` | `74ac4fae9156bc58bcfd69ba8fd16520b9c9abd09ecc6d28260034b90e30dc7b` |
| `README.md` | `ed386251ac281eb7c2ea3e3666d0e65ef40a24103d29b14dc01ce25764055194` |
| `SPEC-E1-cierre-comprobado.md` | `018bb2fca26c6891758d956e2cd94043e669af023adfba604b618df7a90d512e` |
| `comparar.py` | `ae892f478fb87c4d6a9566c332ecb1d620a79f061b7f2d4c523b87f0ddd869ac` |
| `correr.py` | `75b147a298e51dd859a20628a5b78916277a85e22b47b1e88ca488d931119b61` |
| `encargo-mundos-E1.md` | `ea0ffb26bd4918b80676dd2ce61b4326e9ae0c39edcedf8a3a0dbde81ef20086` |
| `entorno.py` | `4a0f73ffe0e8fab946e771c3fa278061beb816adf020591e3e0ce3a98669f7d2` |
| `gemelos.py` | `168c76c9ca26b8ef3d9bc902eefd86ead153362b5c29b3937f34afca723f06bb` |
| `historico/SPEC-E1-v0.1.md` | `4926081f0acb3ef7d7ab08d58c4de6ad813255dcdeb237f594824c4055c201dd` |
| `historico/SPEC-E1-v0.2.md` | `bd466532d32e5e0b22bf07d42fbba39f16a19f6b1257fdad5fdf64c3cdaf16bd` |
| `historico/alarma.py` | `9b0f0dfd373cfff6ce415846942f8e91016e8b61394cd89ab4e9645d9702dd50` |
| `historico/cierre_blindado.py` | `f1b7e38fe8f76a2bd482a4f094d94da67686eef284149e4f9154bf6f70a59c91` |
| `historico/e1_factible.py` | `9d691ca6b334b726075bafa5f9b31b060b400d0237e4d6d00cadff1b4cab1acb` |
| `historico/gemelos.py` | `634030029025b32ad1a8c8a7631a190346bfa5321e003761fcff630b79ab9090` |
| `historico/investigar_solo.py` | `db6dad0b1133bb8b0777cb3c775c799f14d794c45f3c74e7fdf4ad6035d0b72f` |
| `historico/recipiente_estructural.py` | `8b9dcb0aed6111128d591f853e0a37ad8d2b49d8c8f4710092e44e53d2a03883` |
| `historico/regla_sencilla.py` | `036232f3529adfd8f80a126ed40c69de02c54e01f1af5981a23de56cc811c522` |
| `historico/resultados_sonda.json` | `2a6a8d87712d2ee4711e7f0eae9d13baec87a7a56f950efba1955e49285651fe` |
| `investigadores.py` | `175a5b9eaae91ea4020ff9dd42c44f7a5220a66706b06e209c18dd29c5122090` |
| `mecanismos.py` | `42a533f6e4464fd2d76ba0a056e8e1909d19511d2ae0dc3ae14f4772696226fa` |
| `mundos_conocidos.py` | `24cee948b542c25b0a19eb7220f0cbdaf855a752ff43a91048a607794d04a8b5` |
| `pruebas.py` | `f5a9f3aba89abd2c2b67471afe40d0862771b4a6cb9e08890de322c3efcc1058` |
| `recipiente_estructural.py` | `8b9dcb0aed6111128d591f853e0a37ad8d2b49d8c8f4710092e44e53d2a03883` |
| `salidas/conocidos_15.json` | `36d5ebab2e224f464d3f80a448287ba659fc96ab564bf1dfdd3252f94544b844` |
| `salidas/conocidos_15.txt` | `71ea74e9cbba2c7411dee2e4d5ebb84378ced1436b544e03cbdd28d9ed59b6f7` |
| `salidas/conocidos_6.json` | `5691592d163e8cafdc56e589ef542816d0c0f300910c62c7194801f1f0935480` |
| `salidas/conocidos_6.txt` | `42c0a7b221dbb22174e189e94626fa6a873c6e4c28c4c74a8f43dc4757ef699b` |
| `salidas/gemelos.txt` | `b2bd568f9f69531f410a14dfbddad29810510724a7bc23f5dfaa6ef907b398ac` |
| `salidas/mecanismos.txt` | `d0397cc768ece88ea3791dc15eacfbb9d8c494c29dfd3defefc9b4226c63229c` |
| `salidas/pruebas.txt` | `ebcfbd07e4a98c491041fa1f3d95969c7c190060ceeca915c402e6807d12aafe` |
| `salidas/recipiente_estructural.txt` | `b4b4de0f19724a131e328d59b62d4b0623b5819e0fa9d89c0640c3d51dac1f18` |
| `salidas/tabla_15.txt` | `48dc8baf5e3daedbc591945e0216f98fef6929892024b850bcddef64c12aebf2` |
| `salidas/tabla_6.txt` | `288d17f07ddbec3b073760dfd0e9f5c49f7a21e38c13db860d22ba26da689289` |
