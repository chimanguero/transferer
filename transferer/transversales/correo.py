"""Envío de correo con msmtp (ADR 0019). msmtp lee la cuenta y la contraseña de su
propia configuración en el servidor; acá no hay secretos."""

import subprocess

from django.core.mail.backends.base import BaseEmailBackend


class MsmtpBackend(BaseEmailBackend):
    comando = ["msmtp", "--read-envelope-from", "-t"]

    def send_messages(self, email_messages):
        enviados = 0
        for mensaje in email_messages:
            try:
                subprocess.run(
                    self.comando,
                    input=mensaje.message().as_bytes(),
                    check=True,
                    capture_output=True,
                    timeout=60,
                )
            except OSError, subprocess.SubprocessError:
                if not self.fail_silently:
                    raise
                continue
            enviados += 1
        return enviados
