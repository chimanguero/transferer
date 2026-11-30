# Bitácora del servidor `transferer-byjulito`

Registro, en orden, de todo lo que se hizo en el servidor. Sirve para reconstruirlo desde
cero (restricción R26). Nunca incluye secretos. Las contraseñas, claves privadas y tokens
viven en KeePassXC.

## Datos del servidor

| Dato | Valor |
|---|---|
| Proveedor | DonWeb Cloud Server |
| Recursos | 2 vCPU, 4 GB de RAM, 40 GB SSD, 1 TB/mes |
| Sistema | Debian 13 minimal (kernel 6.12) |
| Host del proveedor | `vps-6683631-x.dattaweb.com` |
| IPv4 / IPv6 | `201.32.135.19` / `2800:6c0:6::1016` |
| Nombre del servidor | `transferer-byjulito` |
| Puerto SSH | `5893` (lo define DonWeb en `/etc/ssh/sshd_config`) |
| Consola de emergencia | VNC desde el panel de DonWeb (entra como root con contraseña) |
| DNS | `byjulito.alope.ar` (A y AAAA) y `admin.byjulito.alope.ar`, que apunta a `10.8.0.1`, en Cloudflare, sin proxy |

## 2026-11-29 - Fase 0, pasos 0.4 a 0.6

### Primer acceso

1. Consola VNC probada. Entra como root.
2. Huella del servidor verificada antes de aceptar la primera conexión. En la consola VNC:
   `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`. En la PC:
   `ssh-keygen -lF "[201.32.135.19]:5893"`. Coinciden.
3. Clave principal cargada en root:
   `ssh-copy-id -p 5893 -i ~/.ssh/transferer_principal.pub root@201.32.135.19`.

### Base del sistema (como root)

```bash
apt update && apt full-upgrade -y
apt install -y sudo curl nano          # Debian minimal no las trae
timedatectl set-timezone UTC           # el servidor en UTC; la aplicación muestra la hora de Ushuaia
hostnamectl set-hostname transferer-byjulito
sed -i 's/^127\.0\.1\.1.*/127.0.1.1\ttransferer-byjulito/' /etc/hosts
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
`cat ~/.ssh/transferer_respaldo.pub | ssh -p 5893 -i ~/.ssh/transferer_principal chimango@201.32.135.19 'cat >> ~/.ssh/authorized_keys'`.
Probadas las dos claves. La de respaldo vive solo en KeePassXC.

### SSH solo con claves y un solo puerto

Configuración que trae DonWeb:

- `/etc/ssh/sshd_config` define `Port 22` y `Port 5893` (líneas 14 y 15) y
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

# Solo el puerto 5893
sudo sed -i 's/^Port 22$/#Port 22/' /etc/ssh/sshd_config

sudo sshd -t && sudo systemctl reload ssh
```

Verificación: `sudo sshd -T | grep -E '^(port|permitrootlogin|passwordauthentication|allowusers) '`
devuelve `port 5893`, `permitrootlogin no`, `passwordauthentication no`,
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
sudo ufw allow 5893/tcp
sudo ufw --force enable
# Probado el ingreso desde una terminal nueva; cancelada la red de seguridad:
sudo atq && sudo atrm <número>
```

Estado: `deny (incoming)`, `allow (outgoing)`, solo `5893/tcp` permitido en IPv4 e IPv6.

## Estado al cierre del 2026-11-29

| Qué | Estado |
|---|---|
| Usuario | `chimango`, con `sudo` |
| SSH | Solo clave (principal o respaldo), solo `chimango`, solo el puerto 5893 |
| Root | Sin SSH (ni con certificado de DonWeb); solo consola VNC |
| Parches | Automáticos, diarios |
| Firewall | Todo cerrado salvo 5893/tcp |

## Si perdés el acceso por SSH

1. Entrar por la consola VNC del panel de DonWeb como root (contraseña en KeePassXC).
2. Si el problema es el firewall, correr `ufw disable`, arreglar y volver a activar.
3. Si el problema es SSH, revisar `/etc/ssh/sshd_config.d/10-transferer.conf`, probar con
   `sshd -t` y aplicar con `systemctl reload ssh`.

## Pendiente

- **Paso 0.7:** WireGuard nativo y SSH solo dentro de la VPN.
- **Paso 0.8:** copias con restic y rclone hacia el Drive de la empresa.
- **Con DonWeb:** confirmar virtualización KVM y ciudad del centro de datos; revisar que el
  firewall del panel no bloquee lo que se va a abrir (51820/udp en el 0.7, 443/tcp en la
  Fase 2).
