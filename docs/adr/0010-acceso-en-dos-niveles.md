# ADR 0010 - Acceso en dos niveles con WireGuard nativo

Estado: aceptado
Fecha: 2026-12-08

## Contexto

R25 pide que la webapp para la manager y el dueño esté en internet, con dominio propio,
certificado de Let's Encrypt y verificación en dos pasos (R23), para que entren desde
cualquier equipo sin configurar nada. Todo lo demás (tablets, panel de administración,
base y SSH) va en una red privada virtual. R26 pide que el acceso de administración no se
pierda nunca, con una consola de emergencia independiente de la red.

Este ADR registra cómo quedó armado en la fase 0 (pasos 0.6 y 0.7). El detalle está en
la bitácora y en la configuración de WireGuard del repositorio de la instalación
(ADR 0020).

## Opciones consideradas

- **WireGuard nativo en el servidor.** No depende de Docker. Los equipos se administran a
  mano, y son pocos.
- **wg-easy, un panel que corre dentro de Docker.** Descartada: si Docker se rompe o se
  actualiza mal, el acceso SSH dejaría de funcionar (R26).

## Decisión

Dos niveles de acceso.

- **Internet.** Solo la webapp de manager y dueño, por HTTPS con Caddy, y el túnel de
  WireGuard. Pasa por el panel del proveedor y por el firewall del servidor.
- **Red privada.** WireGuard nativo, con una red propia y el servidor como centro. Ahí
  quedan las tablets (además de su credencial propia, R23), el panel de administración,
  la base y el SSH.

Reglas operativas:

- **SSH solo dentro de la VPN.** Con claves, una principal y una de respaldo guardada
  aparte. En el firewall del servidor, el puerto SSH solo se permite por la interfaz de la
  VPN. El panel del proveedor lo deja abierto. Así, si se perdiera la VPN, alcanza con
  abrirlo en el firewall del servidor desde la consola de emergencia.
- **Firewall del servidor.** Todo entrante cerrado, salvo UDP 51820 (WireGuard). Los
  puertos 80 y 443 se abren con el despliegue (plan, paso 2.5).
- **Sin reenvío de paquetes.** Los equipos hablan solo con el servidor, no entre ellos ni
  hacia internet a través de él.
- **Plan de direcciones.** Está en el repositorio de la instalación. La manager y el dueño
  no van en la VPN.
- **Cambios de firewall o de VPN con reversión automática** (`at`), con una sesión de
  reserva abierta y nunca junto con cambios de SSH (R26).
- **Baja de un equipo.** Se borra su clave de la VPN. Si es una tablet, se revoca además
  su credencial en el sistema (R25).
- **Secretos.** Las claves privadas de WireGuard viven donde fija R23. En el repositorio
  de la instalación queda la configuración sin secretos (R26, ADR 0020).

## Consecuencias

- **Panel de administración.** Responde solo por la red privada. Tiene un nombre propio
  que apunta a la dirección privada del servidor.
- **Tablets.** Mantienen la VPN siempre activa (plan, paso 3.1). Sin VPN no sincronizan.
- **Despliegue.** El paso 2.5 abre 80 y 443. El bloqueo de direcciones atacantes lo hace
  la aplicación (RNF9, ADR 0021).
- **Más tablets que las previstas.** Hace falta ampliar el plan de direcciones.
- **Documentos.** El repositorio de la instalación mantiene el plan de direcciones y el
  alta de equipos (ADR 0020).

## Se reabre si

- La cantidad de equipos hace inmanejable el alta a mano de cada uno.
- Las tablets no pueden mantener la VPN siempre activa en la operación.
