# ADR 0017 - Actualizaciones automáticas: sistema operativo, imágenes y dependencias

Estado: aceptado
Fecha: 2026-12-08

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

Reglas operativas:

- **Versiones fijadas.** Las dependencias y las imágenes del Compose se fijan a una
  versión. Dependabot propone el cambio.
- **Pruebas en verde.** La integración continua (plan, paso 2.2) es el control: sin
  pruebas en verde, nada se integra solo.
- **Falla.** El aviso al administrador (CU-10.05, ADR 0019) cubre lo que corre en el
  servidor: unattended-upgrades y el despliegue. No cubre a Dependabot, que corre en
  GitHub.

## Consecuencias

- **Repositorio.** Agrega la configuración de Dependabot.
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
