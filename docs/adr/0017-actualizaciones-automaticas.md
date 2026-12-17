# ADR 0017 - Actualizaciones automáticas: sistema operativo, imágenes y dependencias

Estado: Reemplazado en parte por ADR 0025
Fecha: 2026-12-08

El ADR 0025 reemplaza el despliegue automático por uno manual. El sistema operativo y
Dependabot siguen como acá.

## Contexto

El administrador no tiene tareas rutinarias (R19, RNF17). Las actualizaciones de seguridad
se aplican dentro de la semana, de forma automática donde se pueda (RNF10). Cuando una
tarea automática falla, el administrador recibe un aviso (RF10.7, CU-10.05, ADR 0019).

## Opciones consideradas

El sistema operativo ya recibe los parches de seguridad con unattended-upgrades. Para las
dependencias y las imágenes, la decisión fija Dependabot, con revisión semanal y
versiones fijadas.

## Decisión

- **Sistema operativo.** unattended-upgrades.
- **Dependencias e imágenes de Docker.** Dependabot revisa cada semana, con las
  versiones fijadas.
  - **Parches y versiones menores.** Se integran solos cuando las pruebas pasan, y el
    despliegue continuo (plan, paso 2.5) los lleva al servidor sin intervención.
  - **Versiones mayores.** Las revisa el administrador.
  - **Versiones menores de Django y de django-allauth.** Las revisa el administrador,
    porque cambian el comportamiento del ingreso y de la seguridad (ADR 0021).
  - **Actualizaciones con migraciones de la base.** Las revisa el administrador, aunque
    sean parches. Volver a la imagen anterior no deshace una migración, así que solo se
    despliega sola una actualización sin migraciones.

Reglas operativas:

- **Versiones fijadas.** Las dependencias y las imágenes del Compose se fijan a una
  versión. Dependabot propone el cambio.
- **Pruebas en verde.** La integración continua (plan, paso 2.2) es el control: sin
  pruebas en verde, nada se integra solo.
- **Ventana de despliegue.** El despliegue automático corre solo dentro de una ventana
  fuera de la operación, que no choca con la copia nocturna ni con el cierre automático de
  los turnos (CU-01.16). La ventana es configuración del servidor. No es un parámetro de
  CU-10.04, que es de la manager. Su valor está en el repositorio de la instalación
  (ADR 0020).
- **Chequeo de salud.** Después de desplegar, se chequea la salud de la aplicación. Si
  falla, el despliegue vuelve solo a la imagen anterior y da un aviso al administrador
  (ADR 0019). Sin esto, una dependencia rota con las pruebas en verde dejaría sin
  despacho a la mañana.
- **Falla.** El aviso al administrador (CU-10.05, ADR 0019) cubre lo que corre en el
  servidor: unattended-upgrades y el despliegue, incluida la vuelta a la imagen
  anterior. No cubre a Dependabot, que corre en GitHub.

## Consecuencias

- **Repositorio.** Agrega la configuración de Dependabot.
- **Despliegue.** El despliegue guarda la imagen anterior y agrega el chequeo de salud y
  la vuelta atrás. La ventana se configura en el servidor y queda en
  los valores de la instalación (ADR 0020).
- **Rama principal.** El requisito de pruebas en verde (plan, paso 2.2) es lo que habilita
  la integración automática de parches y menores.
- **Reglas del negocio con pruebas.** Cuanto mejor cubiertas están (RNF18), más confiable
  es integrar actualizaciones solas.
- **Tablets.** Las actualizaciones de las tablets siguen RNF14 y el ADR 0008. No son parte
  de este ADR.
- **Plazo.** Un cambio de Dependabot integrado con las pruebas en verde se despliega
  solo. Con la revisión semanal, cumple el plazo de RNF10.

## Se reabre si

- Una actualización integrada sola rompe el servicio en producción.
- La cantidad de versiones mayores pendientes se vuelve una tarea rutinaria.
