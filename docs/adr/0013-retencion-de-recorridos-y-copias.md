# ADR 0013 - Retención de recorridos y de copias

Estado: aceptado
Fecha: 2026-12-08

## Contexto

Las posiciones son datos personales, porque permiten saber dónde estuvo una persona. Se
rigen por la Ley 25.326 (R7, RNF11). R7 fija que el recorrido completo se conserva 12
meses. Después se reduce a la posición inicial y final de cada turno y de cada servicio,
más una posición cada 5 minutos, junto con los kilómetros y las horas calculados.

Las copias de seguridad (R20) llevan la base completa, posiciones incluidas. Una copia
vieja conserva recorridos completos que la base ya redujo.

## Opciones consideradas

- **7 diarias, 4 semanales y 12 mensuales.** Descartada: una copia mensual de hace 12
  meses guarda recorridos completos de otros 12 meses anteriores, hasta 24 en total, y
  supera el plazo de R7 y RNF11.
- **7 diarias, 4 semanales y 3 mensuales.** Ninguna copia guarda recorridos completos de
  más de 15 meses.

## Decisión

- **Recorridos.** El recorrido completo se conserva 12 meses. Después, una tarea
  programada (ADR 0015) lo reduce a lo que fija R7 (RF6.8, CU-06.05). La reducción corre
  una vez por noche y usa el rol propio de la base del ADR 0014.
- **Copias.** Se conservan 7 diarias, 4 semanales y 3 mensuales.
- **Plazo máximo.** Ninguna copia guarda recorridos completos de más de 15 meses: 12
  meses de la base más los 3 de la copia mensual más vieja.

## Consecuencias

- **Bitácora.** El pendiente del paso 2.5 en la bitácora del repositorio de la
  instalación ya dice 3 mensuales.
- **Plan.** El paso 2.5 configura la retención de restic con estas cantidades.
- **Restauración.** No se puede volver a un estado de la base de hace más de unos 3
  meses.
- **Documentos.** R7 y RNF11 siguen como están. CU-10.05 remite a este ADR por la
  cantidad de copias conservadas.
- **Prueba de restauración.** Se repite después de cambiar la retención (RNF8).

## Se reabre si

- Cambia el plazo de R7 o la norma aplicable a las posiciones.
- La empresa necesita restaurar la base a un estado de hace más de 3 meses.
