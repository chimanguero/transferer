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

## Tajada 1a+ y entrega 1b (en curso)

El 16 de diciembre de 2026. Cada tajada en su rama y su PR, apilado sobre el anterior,
con pruebas desde el caso, el contrastador y un guardián al final.

### Qué se hizo

| Tajada | Casos y pasos | Puntos | PR |
|---|---|---|---|
| 1a+ | CU-04.08, CU-03.04 2A y CU-03.07 | 9 | #15 |
| Tercerización | CU-04.07 | 7 | #16 |
| Reparto | CU-04.05, CU-03.02 6B y 6D | 8 | #17 |
| Registro de cambios | CU-10.03 | 3 | #18 |
| Lista de pasajeros | CU-03.03, salvo 3D y 5E | 6 | #19 |
| Revertir cambios | CU-04.10 3A a 3G, CU-04.08 5A.4 | - | #20 |
| Avisos, sin tablets | CU-10.01 y 10.02, sin casos que den avisos | 7 | #21 |
| Exportar tercerizados y frontera | CU-09.04 y 09.05 | 6 | #22 |
| Reservas recurrentes | CU-03.05 y 03.06 | 10 | #23 |
| Prueba de solo agregado | ADR 0014 | - | #25 |
| Parámetros | CU-10.04 | 4 | #26 |
| Tareas automáticas | CU-10.05, ADR 0023 | 3 | #27 |
| Lugar y vuelo propios | CU-03.03 3D | - | #28 |

La 2A de CU-03.04 no suma puntos: es una extensión de un caso de la 1a. Revertir
tampoco: sus puntos están en los 12 de CU-04.10, contados en la 1a. La 3D tampoco: sus
puntos están en los 6 de CU-03.03. Los PR #20 a #23 se integraron en la rama de #19 y
llegan a `main` con el #24.

### Horas reales

Medidas con los commits y el registro de la sesión de trabajo, en la hora de la operación.

- **1a+:** de las 3:25 a las 11:42, con una pausa larga en la que el trabajo quedó
  detenido esperando una confirmación. No sirve para medir.
- **Tercerización, reparto, registro y lista de pasajeros:** de las 11:45 a las 12:29,
  unos 45 minutos de trabajo de agentes para 24 puntos.
- **Revertir y avisos:** de las 15:04 a las 15:20, unos 16 minutos de trabajo de agentes,
  con su revisión de seguridad y del contrastador.
- **Exportaciones:** de las 15:20 a las 15:23, más un arreglo del contrastador.
- **Reservas recurrentes:** de las 18:12 a las 18:24, unos 12 minutos para 10 puntos.
- **Parámetros, tareas y lugar propio:** de las 19:16 a las 20:32, una hora y cuarto, con
  dos preguntas a Chimango, un ADR y la revisión de seguridad de las tareas.
- **Revisión de una persona:** sin medir. Se suma al mergear cada PR.

### Velocidad

24 puntos en 45 minutos no es una velocidad de la entrega: falta la revisión, el merge,
la prueba en el navegador y la puesta en marcha, que no se aceleran igual. La medida útil
para fechar el resto de la 1b es la del ciclo completo, de la primera prueba al merge en
`main`, que se toma al cerrar los PR #16 a #19.

### Qué falta de la 1b

El reparto de pasajeros (CU-04.05 4C) y las extensiones de CU-04.02, CU-04.04 y CU-04.10,
que en la 1a se hicieron en su camino principal. Quedan después de la puesta en marcha: el
código se congela hasta entonces y solo se arregla lo que aparece al probar (decisión de
la validación, 2026-12-16).

## Paso 2.5, despliegue (en curso)

Del 16 al 17 de diciembre de 2026, en la hora de la operación. Cada tajada con su
procedimiento escrito antes, ejecutado por una persona en la terminal del servidor, bloque
por bloque, y anotado en la bitácora de la instalación.

### Qué se hizo

| Tajada | Qué | Horas |
|---|---|---|
| T1, pasos 1 y 2 | Docker desde su repositorio, actualizaciones automáticas | 02:13 a 02:45 del 16 |
| T1, pasos 3 a 8 | Base con los tres roles, migraciones con el dueño, web en la VPN | 00:37 a 01:05 del 17 |
| T2 | Caddy con certificado por DNS-01, estáticos, Gunicorn sin publicar | 01:42 a 02:40 |
| Despliegue de una versión | Primer despliegue manual, con su procedimiento | 03:00 a 03:20 |
| T3 | Copia nocturna con su timer y ensayo de restauración | 03:22 a 03:45 |
| T4 | Señal de vida y aviso de la copia por un control externo | 18:20 a 18:50 |

Cada tajada se preparó antes: procedimiento, configuración y una revisión de seguridad. La
preparación de la T2 llevó una hora. Las de la T1 y la T3, menos.

### Lo que enseñó

- **El despliegue no se acelera con agentes.** Los comandos con `sudo` los corre una
  persona, y cada bloque espera su salida. Una tajada lleva de media hora a una hora,
  más la preparación.
- **Los desvíos salen al ejecutar.** Un pegado que no entró en un archivo de entorno, una
  máscara de permisos que dejó archivos sin lectura en la imagen (502 durante cinco
  minutos) y una redirección fuera de `sudo` en la restauración. Ninguno tocó datos. Cada
  uno corrigió su procedimiento.
- **El recorrido de las páginas encuentra lo que las pruebas no ven.** La lista de llaves
  de acceso, que usa una plantilla de allauth, daba error: le faltaba una librería de
  Django. El arreglo trae una prueba que abre todas las pantallas de la cuenta.
- **Lo simple alcanza.** El correo saliente de los avisos pedía una cuenta con
  contraseñas de aplicación que el proveedor no daba. Se reemplazó por el control externo
  de latidos, que ya estaba (ADR 0024). Con el mismo criterio salieron CrowdSec, porque el
  ingreso ya bloquea por dirección (con una prueba detrás de Caddy), y el despliegue
  automático, porque el manual lleva diez minutos (ADR 0025).

### Lo que sigue

1. La prueba en el navegador con el guion del circuito de la manager.
2. T5: dominio público.
