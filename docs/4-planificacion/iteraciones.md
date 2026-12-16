# Iteraciones

Registro del avance de cada entrega, como pide el ajuste continuo de la metodología: qué
se hizo, qué quedó afuera y la velocidad real.

## Entrega 1a, oficina (cierre del código: 2026-12-16)

Del 10 al 16 de diciembre de 2026, según las fechas de los commits. Trabajo con agentes
que escriben código y pruebas, revisado y commiteado por una persona.

### Qué se hizo

| Tajada | Casos y pasos |
|---|---|
| Base técnica | 2.1 Esqueleto, 2.2 Calidad automática, 2.3 Base de la interfaz, 2.4 Datos de demostración |
| Catálogos | CU-02.01 a 02.07 |
| Cuentas 2a y 2b | CU-01.01 a 01.08 |
| Reservas | CU-03.01, 03.02, 03.04 y 03.08, en su camino principal |
| Despacho 4a | CU-04.01, 04.02, 04.03, 04.04 y 04.06, en su camino principal |
| Despacho 4b | CU-04.09 y 04.10 en su camino principal, semana y mes del calendario |
| Despacho 4c | CU-09.01 a 09.03, en PDF y Excel (ADR 0022) |
| Cierre | La hora del vuelo y del barco en la versión publicada y en los archivos |

Al cerrar, el contrastador revisó toda la entrega. No encontró reglas rotas. Encontró la
hora del vuelo y del barco fuera de la versión publicada, que se arregló, y documentos
desactualizados, que se corrigieron en el mismo cierre.

### Qué quedó afuera

- **Para la 1b**, en este orden: tercerización (CU-04.07), reparto (CU-04.05), registro de
  cambios (CU-10.03), lista de pasajeros (CU-03.03), revertir cambios y avisos.
- **Para la tajada 1a+, antes de la puesta en marcha:** cancelar un servicio (CU-04.08),
  cancelar una parte de una reserva (CU-03.04, 2A) y copiar una reserva (CU-03.07).
- **También para la 1b:** reservas recurrentes (CU-03.05 y 03.06), la exportación de
  tercerizados y de la lista de pasajeros (CU-09.04 y 09.05), parámetros y tareas
  automáticas (CU-10.04 y 10.05), y las extensiones de los casos de la 1a.
- **En los archivos exportados:** los nombres de los pasajeros, el proveedor de un
  servicio tercerizado y el reparto. Llegan con sus casos.
- **Para la entrega 3:** servicios iniciados y finalizados, hechos, y la recepción y la
  confirmación de las versiones en la tablet.
- **Prueba manual pendiente:** el panel para exportar del despacho del día tiene pruebas
  automáticas pero no se recorrió en el navegador con datos de demostración.

### Velocidad

| Qué | Puntos |
|---|---|
| Casos marcados "(1a)" en la planificación | 112 |
| Casos adelantados de la 1b (CU-01.04, 01.05, 01.08, 02.03, 02.04, 02.06, 02.07) | 15 |
| Pasos 2.1 a 2.4 | 15 |
| **Total** | **142** |

142 puntos en una semana de calendario. La estimación planeaba unos 10 por semana
(31 horas). La cifra no es comparable sin tres aclaraciones:

- **Puntos de caso completo.** Los casos de la 1a se hicieron en su camino principal, y
  sus puntos incluyen las extensiones. Lo hecho vale menos que lo que suma la tabla.
- **Fechas de commit.** Miden cuándo se integró cada tajada, no las horas trabajadas. El
  análisis de la fase 1 se hizo antes.
- **Agentes.** El ritmo es más alto en altas, bajas, modificaciones y exportaciones. La
  revisión, el despliegue y la prueba en la calle no se aceleran igual.

Para fechar la 1b se mide de nuevo, con las horas reales de la primera tajada.

### Lo que sigue

1. Paso 2.5 en cinco tajadas (T1 a T5), primero entero dentro de la VPN.
2. Puesta en marcha de la 1a: catálogos, capacitación y dos semanas en paralelo con la
   planilla, desde mediados de enero de 2027.
3. Entrega 1b.
