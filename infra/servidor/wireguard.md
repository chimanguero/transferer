# Red privada con WireGuard

WireGuard nativo en el servidor, sin Docker, para que el acceso SSH no dependa de nada más
(R26). La red es `10.8.0.0/24`. Los equipos solo hablan con el servidor; no hay reenvío de
paquetes. Cómo se armó está en la [bitácora](bitacora.md), en el paso 0.7.

## Plan de direcciones

| Dirección | Equipo |
|---|---|
| `10.8.0.1` | Servidor |
| `10.8.0.2` | PC de administración (asus) |
| `10.8.0.3` | Reservada para un segundo equipo de administración |
| `10.8.0.11` a `10.8.0.17` | Tablets (paso 5.1) |

La manager y el dueño no van en la VPN. Usan la webapp por internet (R25).

## Configuración del servidor

`/etc/wireguard/wg0.conf`, sin la clave privada (está en KeePassXC):

```
[Interface]
Address = 10.8.0.1/24
ListenPort = 51820
PrivateKey = <SECRETO>

[Peer]
# pc-chimango
PublicKey = 8h4VJprYU7ktzlBKRhKFn/IDRlc7QpRxAy84u2t5plw=
AllowedIPs = 10.8.0.2/32
```

Clave pública del servidor: `XvFHSRzc5+tLYUkOdizyNyCVod3ptNALJfx2Ov0ogEk=`.

## Dar de alta un equipo nuevo

1. En el equipo nuevo, generar su par de claves. La privada se genera ahí y nunca sale de
   ese equipo:

   ```bash
   cd /etc/wireguard && umask 077
   wg genkey | tee equipo.key | wg pubkey > equipo.pub
   ```

2. En el equipo, crear su configuración con la próxima dirección libre del plan:

   ```
   [Interface]
   Address = 10.8.0.N/32
   PrivateKey = <contenido de equipo.key>

   [Peer]
   PublicKey = XvFHSRzc5+tLYUkOdizyNyCVod3ptNALJfx2Ov0ogEk=
   Endpoint = byjulito.alope.ar:51820
   AllowedIPs = 10.8.0.0/24
   PersistentKeepalive = 25
   ```

3. En el servidor, como root, agregar su `[Peer]` al final de `wg0.conf` y reiniciar:

   ```
   [Peer]
   # nombre-del-equipo
   PublicKey = <contenido de equipo.pub>
   AllowedIPs = 10.8.0.N/32
   ```

   ```bash
   systemctl restart wg-quick@wg0
   ```

4. Verificar desde el equipo con `ping 10.8.0.1`, y en el servidor con `wg show`, que
   tiene que mostrar un *latest handshake* reciente.
5. Anotar el equipo en el plan de direcciones de este archivo y el alta en la bitácora.

## Dar de baja un equipo

Borrar su bloque `[Peer]` de `wg0.conf` y correr `systemctl restart wg-quick@wg0`. Si es una
tablet, revocar además su credencial en el sistema (R25).
