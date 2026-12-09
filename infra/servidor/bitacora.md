# Bitácora del servidor `<servidor>`

Registro, en orden, de todo lo que se hizo en el servidor. Sirve para reconstruirlo desde
cero (restricción R26). Nunca incluye secretos. Las contraseñas, claves privadas y tokens
viven en KeePassXC. El dominio, el nombre del servidor y el remoto de rclone figuran como
`<dominio>`, `<servidor>` y `<remoto>`, y la dirección y el acceso como `<ipv4>`, `<ipv6>`,
`<host-proveedor>` y `<puerto-ssh>`. Sus valores también están en KeePassXC.

## Datos del servidor

| Dato | Valor |
|---|---|
| Proveedor | DonWeb Cloud Server |
| Recursos | 2 vCPU, 4 GB de RAM, 40 GB SSD, 1 TB/mes |
| Sistema | Debian 13 minimal (kernel 6.12) |
| Host del proveedor | `<host-proveedor>` |
| IPv4 / IPv6 | `<ipv4>` / `<ipv6>` |
| Nombre del servidor | `<servidor>` |
| Puerto SSH | `<puerto-ssh>` (lo define DonWeb en `/etc/ssh/sshd_config`) |
| Consola de emergencia | VNC desde el panel de DonWeb (entra como root con contraseña) |
| DNS | `<dominio>` (A y AAAA) y `admin.<dominio>`, que apunta a `10.8.0.1`, en Cloudflare, sin proxy |
| Firewall del panel | Propio de DonWeb, bloquea todo por defecto. Reglas en "Firewall del panel de DonWeb", abajo |
| VPN | WireGuard nativo, red `10.8.0.0/24`, servidor en `10.8.0.1`. Ver [wireguard.md](wireguard.md) |
| Copias | restic con rclone, en la carpeta `transferer-copias` del Drive de la empresa, con un cliente de Google propio (ADR 0001). Contraseña, ID y secreto del cliente en KeePassXC y en el sobre cerrado del comitente |

## 2026-11-29 - Fase 0, pasos 0.4 a 0.6

### Primer acceso

1. Consola VNC probada. Entra como root.
2. Huella del servidor verificada antes de aceptar la primera conexión. En la consola VNC:
   `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`. En la PC:
   `ssh-keygen -lF "[<ipv4>]:<puerto-ssh>"`. Coinciden.
3. Clave principal cargada en root:
   `ssh-copy-id -p <puerto-ssh> -i ~/.ssh/transferer_principal.pub root@<ipv4>`.

### Base del sistema (como root)

```bash
apt update && apt full-upgrade -y
apt install -y sudo curl nano          # Debian minimal no las trae
timedatectl set-timezone UTC           # el servidor en UTC; la aplicación muestra la hora de Ushuaia
hostnamectl set-hostname <servidor>
sed -i 's/^127\.0\.1\.1.*/127.0.1.1\t<servidor>/' /etc/hosts
```

La última línea evita el aviso `sudo: unable to resolve host`. No hay cloud-init, así que el
nombre no se pierde al reiniciar. No se configuró swap porque 4 GB de RAM alcanzan.

### Usuario `chimango`

```bash
adduser chimango
usermod -aG sudo chimango
install -d -m 700 -o chimango -g chimango /home/chimango/.ssh
cp /root/.ssh/authorized_keys /home/chimango/.ssh/authorized_keys
chown chimango:chimango /home/chimango/.ssh/authorized_keys
chmod 600 /home/chimango/.ssh/authorized_keys
```

Desde la PC se agregó la clave de respaldo:
`cat ~/.ssh/transferer_respaldo.pub | ssh -p <puerto-ssh> -i ~/.ssh/transferer_principal chimango@<ipv4> 'cat >> ~/.ssh/authorized_keys'`.
Probadas las dos claves. La de respaldo vive solo en KeePassXC.

### SSH solo con claves y un solo puerto

Configuración que trae DonWeb:

- `/etc/ssh/sshd_config` define `Port 22` y `Port <puerto-ssh>` (líneas 14 y 15) y
  `PermitRootLogin yes` (líneas 34 y 126, fuera de cualquier bloque `Match`). El
  `Include /etc/ssh/sshd_config.d/*.conf` está en la línea 12, antes de todo eso.
- `/etc/ssh/sshd_config.d/80-step.conf`, que se explica más abajo en "Acceso por
  certificado de DonWeb".

Cambios:

```bash
# Configuración propia (copia en infra/servidor/sshd_config.d/10-transferer.conf)
sudo tee /etc/ssh/sshd_config.d/10-transferer.conf > /dev/null <<'EOF'
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AllowUsers chimango
EOF

# Solo el puerto <puerto-ssh>
sudo sed -i 's/^Port 22$/#Port 22/' /etc/ssh/sshd_config

sudo sshd -t && sudo systemctl reload ssh
```

Verificación: `sudo sshd -T | grep -E '^(port|permitrootlogin|passwordauthentication|allowusers) '`
devuelve `port <puerto-ssh>`, `permitrootlogin no`, `passwordauthentication no`,
`allowusers chimango`. Probado desde la PC. Entra `chimango` con clave, y se rechazan
root, la contraseña y el puerto 22.

### Acceso por certificado de DonWeb

`80-step.conf` contiene:

```
TrustedUserCAKeys /etc/ssh/ssh-ca.pub
AuthorizedPrincipalsFile /etc/ssh/auth_principals/%u
```

El servidor acepta certificados SSH firmados por la autoridad de DonWeb para los usuarios
listados en `/etc/ssh/auth_principals/`. Solo existe `/etc/ssh/auth_principals/root`, con
cinco grupos de soporte de DonWeb.

**Decisión: dejarlo como está.** Con `PermitRootLogin no` y `AllowUsers chimango`, ese acceso
por SSH queda bloqueado en la práctica, y después del paso 0.7 el SSH no responde desde
internet. DonWeb conserva la consola VNC, como cualquier proveedor. Si su soporte necesita
entrar por SSH, lo tiene que pedir.

### Parches de seguridad automáticos

```bash
sudo apt install -y unattended-upgrades apt-listchanges
sudo dpkg-reconfigure -plow unattended-upgrades       # respondido "Sí"
sudo systemctl enable --now unattended-upgrades        # completa lo pendiente al apagar
```

Verificación: `/etc/apt/apt.conf.d/20auto-upgrades` tiene las dos opciones en `"1"`;
`systemctl list-timers 'apt-daily*'` muestra `apt-daily.timer` y `apt-daily-upgrade.timer`;
`sudo unattended-upgrade --dry-run --debug` termina en `upgrade result: True`.

### Firewall

```bash
sudo apt install -y ufw at
grep '^IPV6' /etc/default/ufw                          # IPV6=yes
echo "ufw --force disable" | sudo at now + 5 minutes   # red de seguridad
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow <puerto-ssh>/tcp
sudo ufw --force enable
# Probado el ingreso desde una terminal nueva; cancelada la red de seguridad:
sudo atq && sudo atrm <número>
```

Estado: `deny (incoming)`, `allow (outgoing)`, solo `<puerto-ssh>/tcp` permitido en IPv4 e IPv6.

### Estado al cierre del 2026-11-29

| Qué | Estado |
|---|---|
| Usuario | `chimango`, con `sudo` |
| SSH | Solo clave (principal o respaldo), solo `chimango`, solo el puerto <puerto-ssh> |
| Root | Sin SSH (ni con certificado de DonWeb); solo consola VNC |
| Parches | Automáticos, diarios |
| Firewall | Todo cerrado salvo <puerto-ssh>/tcp |

## 2026-11-30 - Fase 0, paso 0.7

### Consola de emergencia silenciosa

Con ufw activo, los avisos `[UFW BLOCK]` llenaban la consola VNC y tapaban lo que se
escribía. Se veían paquetes de descubrimiento de red de DonWeb (UDP 5678, multicast IPv6)
y consultas SNMP (UDP 161) desde `200.58.112.191`, todos bloqueados. Aplicado desde la
consola VNC, como root:

```bash
dmesg -n 1
echo 'kernel.printk = 3 4 1 3' > /etc/sysctl.d/10-consola-silenciosa.conf
```

Los bloqueos siguen registrados en `journalctl -k`.

### Firewall del panel de DonWeb

Además de ufw, el panel de DonWeb tiene un firewall propio delante del servidor. Bloquea
todo el tráfico entrante que no tenga una regla (Drop) y solo admite reglas de entrada.
Para que un puerto responda tiene que estar abierto en los dos lugares. Reglas cargadas en
el panel, cada una para IPv4 `0.0.0.0/0` e IPv6 `::/0`:

| Protocolo | Puerto | Descripción en el panel |
|---|---|---|
| TCP | 80 | HTTP, redirige a HTTPS |
| TCP | 443 | Webapp HTTPS |
| UDP | 443 | Webapp HTTP/3 |
| TCP | <puerto-ssh> | SSH Emergencia |
| UDP | 51820 | Wireguard |

Los puertos 80 y 443 se usan desde la Fase 2.

**Decisión: el <puerto-ssh> queda abierto en el panel.** Desde el 0.7, el SSH público lo
cierra ufw dentro del servidor. Si se perdiera la VPN, alcanza con volver a abrirlo con ufw
desde la consola VNC, sin tener que acordarse de tocar también el panel.

### WireGuard en el servidor (como root)

```bash
apt install -y wireguard qrencode
cd /etc/wireguard && umask 077
wg genkey | tee servidor.key | wg pubkey > servidor.pub
printf '[Interface]\nAddress = 10.8.0.1/24\nListenPort = 51820\nPrivateKey = %s\n' "$(cat servidor.key)" > wg0.conf
ufw allow 51820/udp
systemctl enable --now wg-quick@wg0
```

Quedan `servidor.key`, `servidor.pub` y `wg0.conf` en `/etc/wireguard/`, los tres
`-rw------- root root`. La clave privada está en KeePassXC. La pública es
`XvFHSRzc5+tLYUkOdizyNyCVod3ptNALJfx2Ov0ogEk=`.

El `cd` es obligatorio, porque `sudo -i` deja en `/root`. En el primer intento se creó por
error `/root/wg0.conf` con la clave vacía, y se borró.

No se activa el reenvío de paquetes. Los equipos solo hablan con el servidor, no entre
ellos ni hacia internet a través de él.

### WireGuard en la PC de administración (asus, como root)

```bash
apt install -y wireguard-tools
cd /etc/wireguard && umask 077
wg genkey | tee pc.key | wg pubkey > pc.pub
printf '[Interface]\nAddress = 10.8.0.2/32\nPrivateKey = %s\n\n[Peer]\nPublicKey = XvFHSRzc5+tLYUkOdizyNyCVod3ptNALJfx2Ov0ogEk=\nEndpoint = <dominio>:51820\nAllowedIPs = 10.8.0.0/24\nPersistentKeepalive = 25\n' "$(cat pc.key)" > transferer.conf
systemctl enable wg-quick@transferer
```

La interfaz de la PC se llama `transferer` (`/etc/wireguard/transferer.conf`). `pc.key`
está en KeePassXC. La pública es `8h4VJprYU7ktzlBKRhKFn/IDRlc7QpRxAy84u2t5plw=`. Con
`AllowedIPs = 10.8.0.0/24`, solo el tráfico hacia la red privada pasa por el túnel.

### Alta de la PC en el servidor (como root)

```bash
printf '\n[Peer]\n# pc-chimango\nPublicKey = 8h4VJprYU7ktzlBKRhKFn/IDRlc7QpRxAy84u2t5plw=\nAllowedIPs = 10.8.0.2/32\n' >> /etc/wireguard/wg0.conf
systemctl restart wg-quick@wg0
```

### Verificación desde la PC

```bash
sudo wg-quick up transferer
ping -c 3 10.8.0.1            # 3 recibidos; el primero tarda más mientras se arma el túnel
sudo wg show                  # latest handshake reciente y tráfico en ambos sentidos
ssh -p <puerto-ssh> -i ~/.ssh/transferer_principal chimango@10.8.0.1
```

La PC se conectó por IPv6 (endpoint `[<ipv6>]:51820`). En una red sin IPv6, si
el túnel no levanta, reiniciarlo con `sudo wg-quick down transferer && sudo wg-quick up
transferer`.

En el primer SSH por `10.8.0.1`, ssh avisó que la huella ya era conocida con otra
dirección (la IP pública). Eso confirma que es el mismo servidor.

### SSH solo dentro de la VPN

Desde una sesión abierta por `10.8.0.1`:

```bash
echo "ufw allow <puerto-ssh>/tcp" | sudo at now + 5 minutes     # red de seguridad
sudo ufw allow in on wg0 to any port <puerto-ssh> proto tcp
sudo ufw delete allow <puerto-ssh>/tcp
```

Probado desde terminales nuevas. Por `10.8.0.1` entra y por `<ipv4>` no responde.
Después se canceló la red de seguridad con `sudo atrm 2`.

Estado final de ufw:

```
51820/udp                  ALLOW       Anywhere
<puerto-ssh>/tcp on wg0            ALLOW       Anywhere
51820/udp (v6)             ALLOW       Anywhere (v6)
<puerto-ssh>/tcp (v6) on wg0       ALLOW       Anywhere (v6)
```

El plan de direcciones, la configuración sin secretos y el alta de equipos nuevos están en
[wireguard.md](wireguard.md).

## 2026-11-30 - Fase 0, paso 0.8

### Instalación

Con `apt`, desde los repositorios de Debian 13: restic `0.18.0-1+b4` y rclone `1.60.1+dfsg-4`.
En la PC de administración, rclone también se instaló con `apt`, para autorizar el acceso
al Drive.

### rclone (como root)

El remoto es `<remoto>`, de tipo `drive`, con el permiso `drive.file`. Con ese permiso,
rclone solo ve lo que crea él mismo. Se configuró con `rclone config`, respondiendo "no" a
la configuración automática, porque el servidor no tiene navegador. La autorización se hizo
desde la PC de administración con `rclone authorize "drive" "..."` y la cuenta de Google de
la empresa.

La configuración queda en `/root/.config/rclone/rclone.conf`. Tiene el token, así que hay
una copia en KeePassXC, en la entrada "Copias restic". Se verificó con `rclone about` y
`rclone lsd`. El listado vuelve vacío, como corresponde al permiso acotado.

### restic (como root)

```bash
install -d -m 700 /root/.restic
nano /root/.restic/password          # contraseña de 32 caracteres, en KeePassXC
chmod 600 /root/.restic/password
printf 'RESTIC_REPOSITORY=rclone:<remoto>:transferer-copias\nRESTIC_PASSWORD_FILE=/root/.restic/password\n' > /root/.restic/env
chmod 600 /root/.restic/env
set -a; . /root/.restic/env; set +a
restic init                          # repositorio 5b3bb4fc
```

### Ensayo de restauración

```bash
restic backup /etc/ssh/sshd_config.d          # snapshot cd85b168
restic restore latest --target /tmp/prueba
diff -r /etc/ssh/sshd_config.d /tmp/prueba/etc/ssh/sshd_config.d && echo "Restauración OK"
```

El `diff` no encontró diferencias.

La contraseña de las copias está en KeePassXC. También está en un sobre cerrado que se
entregó al comitente el 2026-11-30, junto con las instrucciones para restaurar.

### Scripts de la imagen de DonWeb

En `/root` hay scripts que vienen con la imagen de DonWeb: `blockIP.sh`, `controla-uptime.sh`,
`controla-uptime3.sh`, `procesos_mysql.sh`, `remove_kernels_viejos.sh` y `uname.sh`. Ninguno
está programado. Root no tiene crontab, `/etc/cron.d` y `/etc/cron.daily` solo tienen tareas
de Debian, y ninguna unidad de systemd los menciona. Son herramientas manuales del
proveedor y no se usan. Se dejan como están.

## 2026-11-30 - Fase 0, paso 0.8: cliente propio de Google

El remoto de rclone usaba el identificador de Google compartido de rclone, que se retira
en 2026. Se pasó a un cliente propio y, como el repositorio solo tenía el ensayo, se
rehízo desde cero.

### Cliente en Google Cloud (cuenta de la empresa)

Proyecto `transferer-copias` con la Google Drive API habilitada. En Google Auth Platform,
la app "Transferer copias" es externa y está **en producción**, así que el token no vence
por tiempo. Tiene un solo permiso, `drive.file`, que queda entre los no sensibles y no
requiere verificación de Google. La página principal es el sitio de la empresa y la
política de privacidad es [docs/privacidad-copias.md](../../docs/privacidad-copias.md).
El cliente es de tipo "App de escritorio", con el nombre `rclone-servidor`. El ID y el
secreto están en KeePassXC, en la entrada "Copias restic".

### Baja del remoto anterior

`rclone purge <remoto>:transferer-copias` falló con `appNotAuthorizedToChild`. La
carpeta tenía un archivo agregado a mano desde el Drive, y con `drive.file` rclone no
puede tocar lo que no creó. Se sacó el archivo y se borró la carpeta desde la web del
Drive. Después, `rclone config delete <remoto>`.

En la carpeta de las copias no va nada más que el repositorio de restic.

También se quitó el acceso del cliente compartido de rclone a la cuenta de Google de la
empresa, desde Seguridad, Conexiones con terceros.

### Remoto nuevo (como root)

Un remoto nuevo con el mismo nombre, `<remoto>`, así que `/root/.restic/env` no
cambia. Se creó con `rclone config`, igual que en el paso 0.8, pero cargando el `client_id` y el
`client_secret` propios. La autorización se hizo otra vez desde la PC de administración
con `rclone authorize "drive" "..."` y la cuenta de la empresa. El token nuevo está en
KeePassXC. Verificado con `rclone about`, `rclone lsd` (vacío) y
`grep -E '^(client_id|scope)' /root/.config/rclone/rclone.conf`.

### restic y ensayo de restauración

El archivo `/root/.restic/env` no cambió.

```bash
set -a; . /root/.restic/env; set +a
restic init                                   # repositorio ac2b4737
restic backup /etc/ssh/sshd_config.d          # snapshot 5221e95f
restic restore latest --target /tmp/prueba
diff -r /etc/ssh/sshd_config.d /tmp/prueba/etc/ssh/sshd_config.d && echo "Restauración OK"
rm -rf /tmp/prueba
```

El `diff` no encontró diferencias.

La contraseña de las copias no cambió. El sobre cerrado del comitente se reimprimió con el
ID y el secreto del cliente, que hacen falta para conectar rclone al restaurar.

## Estado al cierre del 2026-11-30

| Qué | Estado |
|---|---|
| Usuario | `chimango`, con `sudo` |
| SSH | Solo clave (principal o respaldo), solo `chimango`, puerto <puerto-ssh>, solo por `wg0` |
| Acceso habitual | `ssh -p <puerto-ssh> -i ~/.ssh/transferer_principal chimango@10.8.0.1`, por la VPN |
| Root | Sin SSH (ni con certificado de DonWeb); solo consola VNC |
| Parches | Automáticos, diarios |
| Firewall (ufw) | Todo cerrado salvo 51820/udp; <puerto-ssh>/tcp solo en `wg0` |
| Consola VNC | Sin avisos del kernel (`kernel.printk = 3 4 1 3`) |
| Copias | restic hacia el Drive de la empresa, con ensayo de restauración OK; todavía manuales |

## Si perdés el acceso por SSH

1. Entrar por la consola VNC del panel de DonWeb como root (contraseña en KeePassXC).
2. Abrir el SSH público: `ufw allow <puerto-ssh>/tcp`.
3. Entrar por la IP pública
   (`ssh -p <puerto-ssh> -i ~/.ssh/transferer_principal chimango@<ipv4>`) y arreglar
   WireGuard (`systemctl status wg-quick@wg0`, `wg show`). El panel ya permite el <puerto-ssh>,
   así que no hay que tocarlo. Si el problema es SSH, revisar
   `/etc/ssh/sshd_config.d/10-transferer.conf`, probar con `sshd -t` y aplicar con
   `systemctl reload ssh`.
4. Volver a cerrar el SSH público: `ufw delete allow <puerto-ssh>/tcp`.

## Pendiente

- **Paso 2.5:** copia automática nocturna de la base de datos, retención (7 diarias, 4
  semanales, 3 mensuales, ADR 0013), prueba de restauración real y procedimiento de
  copias manuales en la PC de administración y en la de la manager.
- **Hasta el paso 2.5:** usar rclone al menos una vez cada pocos meses (por ejemplo,
  `rclone about <remoto>:`). Google invalida el token si pasan 6 meses sin uso.
- **Con DonWeb:** confirmar virtualización KVM y ciudad del centro de datos.
