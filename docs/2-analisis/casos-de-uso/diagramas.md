# Diagramas de casos de uso

Actores y casos de uso de cada módulo, con sus relaciones. Salen del índice y de las
secciones "Relaciones" de los casos. Las flechas punteadas van del caso que incluye al
incluido y del que extiende al extendido. Los casos de otros módulos figuran en gris.

## Actores

```mermaid
flowchart LR
  A0["Manager"]:::actor
  A1["Dirección"]:::actor
  A2["Chofer"]:::actor
  A3["Administrador"]:::actor
  A4["Sistema (tablet)"]:::actor
  A5["Sistema (servidor)"]:::actor
  M1(["Módulo 1. Cuentas, roles y dispositivos"])
  M2(["Módulo 2. Catálogos"])
  M3(["Módulo 3. Reservas"])
  M4(["Módulo 4. Despacho"])
  M5(["Módulo 5. Ejecución del servicio"])
  M6(["Módulo 6. Seguimiento de la flota"])
  M7(["Módulo 7. Cobros (expansión de finanzas)"])
  M8(["Módulo 8. Flota y personal"])
  M9(["Módulo 9. Reportes y estadísticas"])
  M10(["Módulo 10. Transversales y configuración"])
  A0 --- M1
  A0 --- M2
  A0 --- M3
  A0 --- M4
  A0 --- M6
  A0 --- M7
  A0 --- M8
  A0 --- M9
  A0 --- M10
  A1 --- M1
  A1 --- M2
  A1 --- M3
  A1 --- M4
  A1 --- M6
  A1 --- M7
  A1 --- M8
  A1 --- M9
  A1 --- M10
  A2 --- M1
  A2 --- M5
  A3 --- M1
  A3 --- M10
  A4 --- M1
  A4 --- M5
  A4 --- M6
  A5 --- M1
  A5 --- M6
  A5 --- M7
  A5 --- M10
  classDef actor fill:#eef,stroke:#446
```

## Módulo 1. Cuentas, roles y dispositivos

```mermaid
flowchart LR
  A0["Manager"]:::actor
  A1["Dirección"]:::actor
  A2["Chofer"]:::actor
  A3["Administrador"]:::actor
  A4["Sistema (tablet)"]:::actor
  A5["Sistema (servidor)"]:::actor
  CU01_01(["CU-01.01<br/>Ingresar a la aplicación web"])
  CU01_02(["CU-01.02<br/>Registrar el segundo paso"])
  CU01_03(["CU-01.03<br/>Cambiar la contraseña propia"])
  CU01_04(["CU-01.04<br/>Restablecer la contraseña de un usuario"])
  CU01_05(["CU-01.05<br/>Gestionar las sesiones abiertas"])
  CU01_06(["CU-01.06<br/>Gestionar usuarios"])
  CU01_07(["CU-01.07<br/>Gestionar choferes"])
  CU01_08(["CU-01.08<br/>Restablecer el segundo paso de un usuario"])
  CU01_09(["CU-01.09<br/>Gestionar tablets"])
  CU01_10(["CU-01.10<br/>Asociar una tablet a un vehículo"])
  CU01_11(["CU-01.11<br/>Elegir el PIN"])
  CU01_12(["CU-01.12<br/>Cambiar el PIN"])
  CU01_13(["CU-01.13<br/>Restablecer el PIN de un chofer"])
  CU01_14(["CU-01.14<br/>Tomar turno"])
  CU01_15(["CU-01.15<br/>Cerrar el turno"])
  CU01_16(["CU-01.16<br/>Cerrar los turnos abiertos"])
  CU01_17(["CU-01.17<br/>Avisar los servicios sin finalizar al terminar la jornada"])
  CU05_14(["CU-05.14<br/>Borrar los datos de los días terminados"]):::otro
  CU06_04(["CU-06.04<br/>Vigilar los servicios del día"]):::otro
  CU10_01(["CU-10.01<br/>Dar un aviso"]):::otro
  A0 --- CU01_01
  A1 --- CU01_01
  A0 --- CU01_02
  A1 --- CU01_02
  A0 --- CU01_03
  A1 --- CU01_03
  A0 --- CU01_04
  A0 --- CU01_05
  A1 --- CU01_05
  A3 --- CU01_06
  A0 --- CU01_07
  A3 --- CU01_08
  A3 --- CU01_09
  A0 --- CU01_10
  A2 --- CU01_11
  A2 --- CU01_12
  A0 --- CU01_13
  A1 --- CU01_13
  A2 --- CU01_14
  A2 --- CU01_15
  A4 --- CU01_16
  A5 --- CU01_17
  CU01_11 -. extiende .-> CU01_14
  CU01_14 -. incluye .-> CU10_01
  CU01_16 -. incluye .-> CU05_14
  CU01_17 -. extiende .-> CU06_04
  classDef actor fill:#eef,stroke:#446
  classDef otro fill:#eee,stroke:#999,color:#555
```

## Módulo 2. Catálogos

```mermaid
flowchart LR
  A0["Manager"]:::actor
  A1["Dirección"]:::actor
  CU02_01(["CU-02.01<br/>Gestionar clientes"])
  CU02_02(["CU-02.02<br/>Gestionar lugares"])
  CU02_03(["CU-02.03<br/>Gestionar proveedores"])
  CU02_04(["CU-02.04<br/>Gestionar contactos"])
  CU02_05(["CU-02.05<br/>Gestionar vehículos"])
  CU02_06(["CU-02.06<br/>Marcar un vehículo como no disponible"])
  CU02_07(["CU-02.07<br/>Buscar en un catálogo"])
  CU03_01(["CU-03.01<br/>Crear una reserva"]):::otro
  CU03_02(["CU-03.02<br/>Modificar una reserva"]):::otro
  CU03_03(["CU-03.03<br/>Cargar la lista de pasajeros"]):::otro
  CU03_05(["CU-03.05<br/>Crear una reserva recurrente"]):::otro
  CU03_06(["CU-03.06<br/>Modificar o cancelar una reserva recurrente"]):::otro
  CU04_04(["CU-04.04<br/>Modificar un servicio"]):::otro
  CU04_05(["CU-04.05<br/>Repartir una reserva entre servicios"]):::otro
  CU04_06(["CU-04.06<br/>Asignar vehículo y chofer a un servicio"]):::otro
  CU04_07(["CU-04.07<br/>Tercerizar un servicio"]):::otro
  CU04_08(["CU-04.08<br/>Cancelar un servicio"]):::otro
  A0 --- CU02_01
  A0 --- CU02_02
  A0 --- CU02_03
  A0 --- CU02_04
  A0 --- CU02_05
  A0 --- CU02_06
  A0 --- CU02_07
  A1 --- CU02_07
  CU02_01 -. extiende .-> CU03_01
  CU02_01 -. extiende .-> CU03_02
  CU02_01 -. extiende .-> CU03_05
  CU02_01 -. extiende .-> CU03_06
  CU02_02 -. extiende .-> CU03_01
  CU02_02 -. extiende .-> CU03_02
  CU02_02 -. extiende .-> CU03_03
  CU02_02 -. extiende .-> CU03_05
  CU02_02 -. extiende .-> CU03_06
  CU02_03 -. extiende .-> CU04_07
  CU02_04 -. extiende .-> CU03_01
  CU02_04 -. extiende .-> CU03_02
  CU02_04 -. extiende .-> CU03_05
  CU02_04 -. extiende .-> CU03_06
  CU04_04 -. extiende .-> CU02_05
  CU04_04 -. extiende .-> CU02_06
  CU04_05 -. extiende .-> CU02_05
  CU04_06 -. extiende .-> CU02_05
  CU04_06 -. extiende .-> CU02_06
  CU04_07 -. extiende .-> CU02_05
  CU04_07 -. extiende .-> CU02_06
  CU04_08 -. extiende .-> CU02_06
  classDef actor fill:#eef,stroke:#446
  classDef otro fill:#eee,stroke:#999,color:#555
```

## Módulo 3. Reservas

Los casos CU-07.x y CU-05.08 son de la expansión de finanzas y no entran en la primera
versión.

```mermaid
flowchart LR
  A0["Manager"]:::actor
  A1["Dirección"]:::actor
  CU03_01(["CU-03.01<br/>Crear una reserva"])
  CU03_02(["CU-03.02<br/>Modificar una reserva"])
  CU03_03(["CU-03.03<br/>Cargar la lista de pasajeros"])
  CU03_04(["CU-03.04<br/>Cancelar una reserva"])
  CU03_05(["CU-03.05<br/>Crear una reserva recurrente"])
  CU03_06(["CU-03.06<br/>Modificar o cancelar una reserva recurrente"])
  CU03_07(["CU-03.07<br/>Copiar una reserva"])
  CU03_08(["CU-03.08<br/>Consultar las reservas"])
  CU02_01(["CU-02.01<br/>Gestionar clientes"]):::otro
  CU02_02(["CU-02.02<br/>Gestionar lugares"]):::otro
  CU02_04(["CU-02.04<br/>Gestionar contactos"]):::otro
  CU04_01(["CU-04.01<br/>Consultar el calendario de reservas y servicios"]):::otro
  CU04_04(["CU-04.04<br/>Modificar un servicio"]):::otro
  CU04_05(["CU-04.05<br/>Repartir una reserva entre servicios"]):::otro
  CU04_06(["CU-04.06<br/>Asignar vehículo y chofer a un servicio"]):::otro
  CU04_07(["CU-04.07<br/>Tercerizar un servicio"]):::otro
  CU04_08(["CU-04.08<br/>Cancelar un servicio"]):::otro
  CU04_09(["CU-04.09<br/>Publicar el día"]):::otro
  CU04_10(["CU-04.10<br/>Publicar o revertir los cambios"]):::otro
  CU07_02(["CU-07.02<br/>Registrar un cobro desde la oficina"]):::otro
  CU07_06(["CU-07.06<br/>Corregir un cobro"]):::otro
  CU09_07(["CU-09.07<br/>Exportar un listado o una estadística"]):::otro
  A0 --- CU03_01
  A0 --- CU03_02
  A0 --- CU03_03
  A0 --- CU03_04
  A0 --- CU03_05
  A0 --- CU03_06
  A0 --- CU03_07
  A0 --- CU03_08
  A1 --- CU03_08
  CU02_01 -. extiende .-> CU03_01
  CU02_01 -. extiende .-> CU03_02
  CU02_01 -. extiende .-> CU03_05
  CU02_01 -. extiende .-> CU03_06
  CU02_02 -. extiende .-> CU03_01
  CU02_02 -. extiende .-> CU03_02
  CU02_02 -. extiende .-> CU03_03
  CU02_02 -. extiende .-> CU03_05
  CU02_02 -. extiende .-> CU03_06
  CU02_04 -. extiende .-> CU03_01
  CU02_04 -. extiende .-> CU03_02
  CU02_04 -. extiende .-> CU03_05
  CU02_04 -. extiende .-> CU03_06
  CU03_01 -. extiende .-> CU03_04
  CU03_01 -. extiende .-> CU04_10
  CU03_02 -. extiende .-> CU03_08
  CU03_02 -. extiende .-> CU04_09
  CU03_02 -. extiende .-> CU07_02
  CU03_03 -. extiende .-> CU03_01
  CU03_03 -. extiende .-> CU03_02
  CU03_03 -. extiende .-> CU03_05
  CU03_03 -. extiende .-> CU03_06
  CU03_03 -. extiende .-> CU03_08
  CU03_03 -. extiende .-> CU04_09
  CU03_04 -. extiende .-> CU03_08
  CU03_04 -. extiende .-> CU04_08
  CU03_06 -. incluye .-> CU03_02
  CU03_06 -. incluye .-> CU03_04
  CU03_06 -. extiende .-> CU03_08
  CU03_07 -. incluye .-> CU03_01
  CU03_07 -. extiende .-> CU03_04
  CU03_07 -. extiende .-> CU03_08
  CU03_07 -. extiende .-> CU04_10
  CU04_01 -. incluye .-> CU03_08
  CU04_04 -. extiende .-> CU03_02
  CU04_04 -. extiende .-> CU03_04
  CU04_04 -. extiende .-> CU03_06
  CU04_05 -. extiende .-> CU03_02
  CU04_05 -. extiende .-> CU03_06
  CU04_06 -. extiende .-> CU03_02
  CU04_06 -. extiende .-> CU03_06
  CU04_07 -. extiende .-> CU03_02
  CU04_07 -. extiende .-> CU03_06
  CU04_08 -. extiende .-> CU03_02
  CU04_08 -. extiende .-> CU03_04
  CU04_08 -. extiende .-> CU03_06
  CU04_10 -. extiende .-> CU03_02
  CU04_10 -. extiende .-> CU03_03
  CU04_10 -. extiende .-> CU03_04
  CU04_10 -. extiende .-> CU03_06
  CU07_06 -. extiende .-> CU03_02
  CU09_07 -. extiende .-> CU03_08
  classDef actor fill:#eef,stroke:#446
  classDef otro fill:#eee,stroke:#999,color:#555
```

## Módulo 4. Despacho

Los casos CU-07.x y CU-05.08 son de la expansión de finanzas y no entran en la primera
versión.

```mermaid
flowchart LR
  A0["Manager"]:::actor
  A1["Dirección"]:::actor
  CU04_01(["CU-04.01<br/>Consultar el calendario de reservas y servicios"])
  CU04_02(["CU-04.02<br/>Consultar la disponibilidad de vehículos y choferes"])
  CU04_03(["CU-04.03<br/>Armar un servicio"])
  CU04_04(["CU-04.04<br/>Modificar un servicio"])
  CU04_05(["CU-04.05<br/>Repartir una reserva entre servicios"])
  CU04_06(["CU-04.06<br/>Asignar vehículo y chofer a un servicio"])
  CU04_07(["CU-04.07<br/>Tercerizar un servicio"])
  CU04_08(["CU-04.08<br/>Cancelar un servicio"])
  CU04_09(["CU-04.09<br/>Publicar el día"])
  CU04_10(["CU-04.10<br/>Publicar o revertir los cambios"])
  CU04_11(["CU-04.11<br/>Consultar la recepción de cada versión"])
  CU04_12(["CU-04.12<br/>Consultar los hechos de un servicio"])
  CU04_13(["CU-04.13<br/>Registrar un hecho en lugar del chofer"])
  CU02_03(["CU-02.03<br/>Gestionar proveedores"]):::otro
  CU02_05(["CU-02.05<br/>Gestionar vehículos"]):::otro
  CU02_06(["CU-02.06<br/>Marcar un vehículo como no disponible"]):::otro
  CU03_01(["CU-03.01<br/>Crear una reserva"]):::otro
  CU03_02(["CU-03.02<br/>Modificar una reserva"]):::otro
  CU03_03(["CU-03.03<br/>Cargar la lista de pasajeros"]):::otro
  CU03_04(["CU-03.04<br/>Cancelar una reserva"]):::otro
  CU03_06(["CU-03.06<br/>Modificar o cancelar una reserva recurrente"]):::otro
  CU03_07(["CU-03.07<br/>Copiar una reserva"]):::otro
  CU03_08(["CU-03.08<br/>Consultar las reservas"]):::otro
  CU06_02(["CU-06.02<br/>Ver el mapa de la flota"]):::otro
  CU06_03(["CU-06.03<br/>Consultar un recorrido"]):::otro
  CU07_01(["CU-07.01<br/>Consultar el estado de cobro de las reservas"]):::otro
  CU07_02(["CU-07.02<br/>Registrar un cobro desde la oficina"]):::otro
  CU07_03(["CU-07.03<br/>Calcular la equivalencia de un cobro"]):::otro
  CU07_06(["CU-07.06<br/>Corregir un cobro"]):::otro
  CU08_01(["CU-08.01<br/>Consultar el trabajo de los choferes"]):::otro
  CU08_02(["CU-08.02<br/>Consultar el uso de los vehículos"]):::otro
  CU09_01(["CU-09.01<br/>Exportar la hoja de ruta"]):::otro
  CU09_02(["CU-09.02<br/>Exportar la agenda del día"]):::otro
  CU09_03(["CU-09.03<br/>Exportar la agenda de un chofer"]):::otro
  CU09_04(["CU-09.04<br/>Exportar los servicios tercerizados a un proveedor"]):::otro
  CU09_05(["CU-09.05<br/>Exportar la lista de pasajeros para la frontera"]):::otro
  CU10_02(["CU-10.02<br/>Ver los avisos"]):::otro
  A0 --- CU04_01
  A1 --- CU04_01
  A0 --- CU04_02
  A1 --- CU04_02
  A0 --- CU04_03
  A0 --- CU04_04
  A0 --- CU04_05
  A0 --- CU04_06
  A0 --- CU04_07
  A0 --- CU04_08
  A0 --- CU04_09
  A0 --- CU04_10
  A0 --- CU04_11
  A1 --- CU04_11
  A0 --- CU04_12
  A1 --- CU04_12
  A0 --- CU04_13
  CU02_03 -. extiende .-> CU04_07
  CU03_01 -. extiende .-> CU04_10
  CU03_02 -. extiende .-> CU04_09
  CU03_03 -. extiende .-> CU04_09
  CU03_04 -. extiende .-> CU04_08
  CU03_07 -. extiende .-> CU04_10
  CU04_01 -. incluye .-> CU03_08
  CU04_01 -. incluye .-> CU04_12
  CU04_02 -. extiende .-> CU04_01
  CU04_03 -. extiende .-> CU04_01
  CU04_03 -. extiende .-> CU04_05
  CU04_04 -. extiende .-> CU02_05
  CU04_04 -. extiende .-> CU02_06
  CU04_04 -. extiende .-> CU03_02
  CU04_04 -. extiende .-> CU03_04
  CU04_04 -. extiende .-> CU03_06
  CU04_04 -. extiende .-> CU04_01
  CU04_04 -. extiende .-> CU04_03
  CU04_04 -. extiende .-> CU04_07
  CU04_04 -. extiende .-> CU04_09
  CU04_04 -. extiende .-> CU04_10
  CU04_05 -. extiende .-> CU02_05
  CU04_05 -. extiende .-> CU03_02
  CU04_05 -. extiende .-> CU03_06
  CU04_05 -. extiende .-> CU04_01
  CU04_05 -. extiende .-> CU04_03
  CU04_05 -. extiende .-> CU04_07
  CU04_05 -. extiende .-> CU04_09
  CU04_05 -. extiende .-> CU04_10
  CU04_06 -. extiende .-> CU02_05
  CU04_06 -. extiende .-> CU02_06
  CU04_06 -. extiende .-> CU03_02
  CU04_06 -. extiende .-> CU03_06
  CU04_06 -. extiende .-> CU04_01
  CU04_06 -. incluye .-> CU04_02
  CU04_06 -. extiende .-> CU04_03
  CU04_06 -. extiende .-> CU04_04
  CU04_06 -. extiende .-> CU04_07
  CU04_06 -. extiende .-> CU04_09
  CU04_06 -. extiende .-> CU04_10
  CU04_07 -. extiende .-> CU02_05
  CU04_07 -. extiende .-> CU02_06
  CU04_07 -. extiende .-> CU03_02
  CU04_07 -. extiende .-> CU03_06
  CU04_07 -. extiende .-> CU04_01
  CU04_07 -. extiende .-> CU04_02
  CU04_07 -. extiende .-> CU04_03
  CU04_07 -. extiende .-> CU04_04
  CU04_07 -. extiende .-> CU04_09
  CU04_07 -. extiende .-> CU04_10
  CU04_08 -. extiende .-> CU02_06
  CU04_08 -. extiende .-> CU03_02
  CU04_08 -. extiende .-> CU03_04
  CU04_08 -. extiende .-> CU03_06
  CU04_08 -. extiende .-> CU04_01
  CU04_08 -. extiende .-> CU04_04
  CU04_08 -. extiende .-> CU04_07
  CU04_08 -. extiende .-> CU04_10
  CU04_09 -. extiende .-> CU04_01
  CU04_10 -. extiende .-> CU03_02
  CU04_10 -. extiende .-> CU03_03
  CU04_10 -. extiende .-> CU03_04
  CU04_10 -. extiende .-> CU03_06
  CU04_10 -. extiende .-> CU04_01
  CU04_10 -. extiende .-> CU04_03
  CU04_10 -. extiende .-> CU04_04
  CU04_10 -. extiende .-> CU04_05
  CU04_10 -. extiende .-> CU04_06
  CU04_10 -. extiende .-> CU04_07
  CU04_10 -. extiende .-> CU04_08
  CU04_10 -. extiende .-> CU04_09
  CU04_10 -. extiende .-> CU07_02
  CU04_11 -. extiende .-> CU04_09
  CU04_11 -. extiende .-> CU04_10
  CU04_12 -. extiende .-> CU06_02
  CU04_12 -. extiende .-> CU08_01
  CU04_12 -. extiende .-> CU08_02
  CU04_13 -. extiende .-> CU04_07
  CU04_13 -. extiende .-> CU04_12
  CU04_13 -. incluye .-> CU07_03
  CU06_03 -. extiende .-> CU04_12
  CU07_01 -. extiende .-> CU04_01
  CU07_02 -. extiende .-> CU04_07
  CU07_02 -. extiende .-> CU04_12
  CU07_02 -. extiende .-> CU04_13
  CU07_06 -. extiende .-> CU04_12
  CU07_06 -. extiende .-> CU04_13
  CU08_01 -. extiende .-> CU04_02
  CU09_01 -. extiende .-> CU04_01
  CU09_01 -. extiende .-> CU04_09
  CU09_02 -. extiende .-> CU04_01
  CU09_02 -. extiende .-> CU04_09
  CU09_03 -. extiende .-> CU04_01
  CU09_03 -. extiende .-> CU04_09
  CU09_04 -. extiende .-> CU04_01
  CU09_04 -. extiende .-> CU04_07
  CU09_05 -. extiende .-> CU04_01
  CU10_02 -. extiende .-> CU04_01
  classDef actor fill:#eef,stroke:#446
  classDef otro fill:#eee,stroke:#999,color:#555
```

## Módulo 5. Ejecución del servicio

Los casos CU-07.x y CU-05.08 son de la expansión de finanzas y no entran en la primera
versión.

```mermaid
flowchart LR
  A2["Chofer"]:::actor
  A4["Sistema (tablet)"]:::actor
  CU05_01(["CU-05.01<br/>Ver la hoja de ruta"])
  CU05_02(["CU-05.02<br/>Confirmar una versión"])
  CU05_03(["CU-05.03<br/>Ver el servicio iniciado"])
  CU05_04(["CU-05.04<br/>Detectar la llegada a una parada"])
  CU05_05(["CU-05.05<br/>Registrar la llegada a una parada"])
  CU05_06(["CU-05.06<br/>Registrar la búsqueda de los pasajeros"])
  CU05_07(["CU-05.07<br/>Registrar la entrega de los pasajeros"])
  CU05_08(["CU-05.08<br/>Registrar un cobro"])
  CU05_09(["CU-05.09<br/>Registrar una incidencia"])
  CU05_10(["CU-05.10<br/>Anular un hecho"])
  CU05_11(["CU-05.11<br/>Abrir la navegación a la próxima parada"])
  CU05_12(["CU-05.12<br/>Llamar al contacto de una reserva"])
  CU05_13(["CU-05.13<br/>Sincronizar la tablet"])
  CU05_14(["CU-05.14<br/>Borrar los datos de los días terminados"])
  CU01_16(["CU-01.16<br/>Cerrar los turnos abiertos"]):::otro
  CU07_03(["CU-07.03<br/>Calcular la equivalencia de un cobro"]):::otro
  CU07_06(["CU-07.06<br/>Corregir un cobro"]):::otro
  A2 --- CU05_01
  A2 --- CU05_02
  A2 --- CU05_03
  A4 --- CU05_04
  A2 --- CU05_05
  A2 --- CU05_06
  A2 --- CU05_07
  A2 --- CU05_08
  A2 --- CU05_09
  A2 --- CU05_10
  A2 --- CU05_11
  A2 --- CU05_12
  A4 --- CU05_13
  A4 --- CU05_14
  CU01_16 -. incluye .-> CU05_14
  CU05_01 -. extiende .-> CU05_13
  CU05_02 -. extiende .-> CU05_01
  CU05_02 -. extiende .-> CU05_13
  CU05_03 -. extiende .-> CU05_01
  CU05_05 -. extiende .-> CU05_03
  CU05_05 -. extiende .-> CU05_04
  CU05_05 -. extiende .-> CU05_10
  CU05_06 -. extiende .-> CU05_03
  CU05_06 -. extiende .-> CU05_10
  CU05_07 -. extiende .-> CU05_03
  CU05_07 -. extiende .-> CU05_10
  CU05_08 -. extiende .-> CU05_03
  CU05_08 -. extiende .-> CU05_10
  CU05_09 -. extiende .-> CU05_03
  CU05_09 -. extiende .-> CU05_10
  CU05_10 -. extiende .-> CU05_03
  CU05_10 -. extiende .-> CU05_04
  CU05_10 -. extiende .-> CU05_05
  CU05_10 -. extiende .-> CU05_06
  CU05_10 -. extiende .-> CU05_07
  CU05_10 -. extiende .-> CU05_08
  CU05_10 -. extiende .-> CU05_09
  CU05_11 -. extiende .-> CU05_03
  CU05_12 -. extiende .-> CU05_01
  CU05_12 -. extiende .-> CU05_03
  CU05_12 -. extiende .-> CU05_06
  CU05_13 -. incluye .-> CU07_03
  CU05_14 -. extiende .-> CU05_13
  CU07_06 -. extiende .-> CU05_08
  CU07_06 -. extiende .-> CU05_10
  classDef actor fill:#eef,stroke:#446
  classDef otro fill:#eee,stroke:#999,color:#555
```

## Módulo 6. Seguimiento de la flota

```mermaid
flowchart LR
  A0["Manager"]:::actor
  A1["Dirección"]:::actor
  A4["Sistema (tablet)"]:::actor
  A5["Sistema (servidor)"]:::actor
  CU06_01(["CU-06.01<br/>Registrar la posición del vehículo"])
  CU06_02(["CU-06.02<br/>Ver el mapa de la flota"])
  CU06_03(["CU-06.03<br/>Consultar un recorrido"])
  CU06_04(["CU-06.04<br/>Vigilar los servicios del día"])
  CU06_05(["CU-06.05<br/>Reducir los recorridos antiguos"])
  CU01_17(["CU-01.17<br/>Avisar los servicios sin finalizar al terminar la jornada"]):::otro
  CU04_12(["CU-04.12<br/>Consultar los hechos de un servicio"]):::otro
  CU10_01(["CU-10.01<br/>Dar un aviso"]):::otro
  A4 --- CU06_01
  A0 --- CU06_02
  A1 --- CU06_02
  A0 --- CU06_03
  A1 --- CU06_03
  A5 --- CU06_04
  A5 --- CU06_05
  CU01_17 -. extiende .-> CU06_04
  CU04_12 -. extiende .-> CU06_02
  CU06_03 -. extiende .-> CU04_12
  CU06_04 -. incluye .-> CU10_01
  classDef actor fill:#eef,stroke:#446
  classDef otro fill:#eee,stroke:#999,color:#555
```

## Módulo 7. Cobros

Queda para la expansión de finanzas y no entra en la primera versión. Lo mismo CU-05.08
y los casos de otros módulos que lo usan.

```mermaid
flowchart LR
  A0["Manager"]:::actor
  A1["Dirección"]:::actor
  A5["Sistema (servidor)"]:::actor
  CU07_01(["CU-07.01<br/>Consultar el estado de cobro de las reservas"])
  CU07_02(["CU-07.02<br/>Registrar un cobro desde la oficina"])
  CU07_03(["CU-07.03<br/>Calcular la equivalencia de un cobro"])
  CU07_04(["CU-07.04<br/>Obtener la cotización del día"])
  CU07_05(["CU-07.05<br/>Fijar la cotización del día"])
  CU07_06(["CU-07.06<br/>Corregir un cobro"])
  CU07_07(["CU-07.07<br/>Consultar los cobros de un período"])
  CU03_02(["CU-03.02<br/>Modificar una reserva"]):::otro
  CU04_01(["CU-04.01<br/>Consultar el calendario de reservas y servicios"]):::otro
  CU04_07(["CU-04.07<br/>Tercerizar un servicio"]):::otro
  CU04_10(["CU-04.10<br/>Publicar o revertir los cambios"]):::otro
  CU04_12(["CU-04.12<br/>Consultar los hechos de un servicio"]):::otro
  CU04_13(["CU-04.13<br/>Registrar un hecho en lugar del chofer"]):::otro
  CU05_08(["CU-05.08<br/>Registrar un cobro"]):::otro
  CU05_10(["CU-05.10<br/>Anular un hecho"]):::otro
  CU05_13(["CU-05.13<br/>Sincronizar la tablet"]):::otro
  CU10_01(["CU-10.01<br/>Dar un aviso"]):::otro
  A0 --- CU07_01
  A1 --- CU07_01
  A0 --- CU07_02
  A5 --- CU07_03
  A5 --- CU07_04
  A0 --- CU07_05
  A0 --- CU07_06
  A0 --- CU07_07
  A1 --- CU07_07
  CU03_02 -. extiende .-> CU07_02
  CU04_10 -. extiende .-> CU07_02
  CU04_13 -. incluye .-> CU07_03
  CU05_13 -. incluye .-> CU07_03
  CU07_01 -. extiende .-> CU04_01
  CU07_02 -. extiende .-> CU04_07
  CU07_02 -. extiende .-> CU04_12
  CU07_02 -. extiende .-> CU04_13
  CU07_02 -. incluye .-> CU07_03
  CU07_04 -. incluye .-> CU10_01
  CU07_06 -. extiende .-> CU03_02
  CU07_06 -. extiende .-> CU04_12
  CU07_06 -. extiende .-> CU04_13
  CU07_06 -. extiende .-> CU05_08
  CU07_06 -. extiende .-> CU05_10
  CU07_06 -. extiende .-> CU07_02
  CU07_06 -. extiende .-> CU07_03
  CU07_06 -. incluye .-> CU07_03
  CU07_06 -. extiende .-> CU07_05
  classDef actor fill:#eef,stroke:#446
  classDef otro fill:#eee,stroke:#999,color:#555
```

## Módulo 8. Flota y personal

```mermaid
flowchart LR
  A0["Manager"]:::actor
  A1["Dirección"]:::actor
  CU08_01(["CU-08.01<br/>Consultar el trabajo de los choferes"])
  CU08_02(["CU-08.02<br/>Consultar el uso de los vehículos"])
  CU08_03(["CU-08.03<br/>Registrar el odómetro de un vehículo"])
  CU04_02(["CU-04.02<br/>Consultar la disponibilidad de vehículos y choferes"]):::otro
  CU04_12(["CU-04.12<br/>Consultar los hechos de un servicio"]):::otro
  A0 --- CU08_01
  A1 --- CU08_01
  A0 --- CU08_02
  A1 --- CU08_02
  A0 --- CU08_03
  CU04_12 -. extiende .-> CU08_01
  CU04_12 -. extiende .-> CU08_02
  CU08_01 -. extiende .-> CU04_02
  classDef actor fill:#eef,stroke:#446
  classDef otro fill:#eee,stroke:#999,color:#555
```

## Módulo 9. Reportes y estadísticas

```mermaid
flowchart LR
  A0["Manager"]:::actor
  A1["Dirección"]:::actor
  CU09_01(["CU-09.01<br/>Exportar la hoja de ruta"])
  CU09_02(["CU-09.02<br/>Exportar la agenda del día"])
  CU09_03(["CU-09.03<br/>Exportar la agenda de un chofer"])
  CU09_04(["CU-09.04<br/>Exportar los servicios tercerizados a un proveedor"])
  CU09_05(["CU-09.05<br/>Exportar la lista de pasajeros para la frontera"])
  CU09_06(["CU-09.06<br/>Consultar las estadísticas de un período"])
  CU09_07(["CU-09.07<br/>Exportar un listado o una estadística"])
  CU03_08(["CU-03.08<br/>Consultar las reservas"]):::otro
  CU04_01(["CU-04.01<br/>Consultar el calendario de reservas y servicios"]):::otro
  CU04_07(["CU-04.07<br/>Tercerizar un servicio"]):::otro
  CU04_09(["CU-04.09<br/>Publicar el día"]):::otro
  A0 --- CU09_01
  A1 --- CU09_01
  A0 --- CU09_02
  A0 --- CU09_03
  A0 --- CU09_04
  A0 --- CU09_05
  A0 --- CU09_06
  A1 --- CU09_06
  A0 --- CU09_07
  A1 --- CU09_07
  CU09_01 -. extiende .-> CU04_01
  CU09_01 -. extiende .-> CU04_09
  CU09_02 -. extiende .-> CU04_01
  CU09_02 -. extiende .-> CU04_09
  CU09_03 -. extiende .-> CU04_01
  CU09_03 -. extiende .-> CU04_09
  CU09_04 -. extiende .-> CU04_01
  CU09_04 -. extiende .-> CU04_07
  CU09_05 -. extiende .-> CU04_01
  CU09_07 -. extiende .-> CU03_08
  classDef actor fill:#eef,stroke:#446
  classDef otro fill:#eee,stroke:#999,color:#555
```

## Módulo 10. Transversales y configuración

```mermaid
flowchart LR
  A0["Manager"]:::actor
  A1["Dirección"]:::actor
  A3["Administrador"]:::actor
  A5["Sistema (servidor)"]:::actor
  CU10_01(["CU-10.01<br/>Dar un aviso"])
  CU10_02(["CU-10.02<br/>Ver los avisos"])
  CU10_03(["CU-10.03<br/>Ver el registro de cambios"])
  CU10_04(["CU-10.04<br/>Configurar los parámetros"])
  CU10_05(["CU-10.05<br/>Ejecutar las tareas automáticas"])
  CU01_14(["CU-01.14<br/>Tomar turno"]):::otro
  CU04_01(["CU-04.01<br/>Consultar el calendario de reservas y servicios"]):::otro
  CU06_04(["CU-06.04<br/>Vigilar los servicios del día"]):::otro
  CU07_04(["CU-07.04<br/>Obtener la cotización del día"]):::otro
  A5 --- CU10_01
  A0 --- CU10_02
  A1 --- CU10_02
  A0 --- CU10_03
  A1 --- CU10_03
  A3 --- CU10_04
  A5 --- CU10_05
  CU01_14 -. incluye .-> CU10_01
  CU06_04 -. incluye .-> CU10_01
  CU07_04 -. incluye .-> CU10_01
  CU10_02 -. extiende .-> CU04_01
  classDef actor fill:#eef,stroke:#446
  classDef otro fill:#eee,stroke:#999,color:#555
```
