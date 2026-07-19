"""
Adaptateur : envoi d'e-mails via SMTP (smtplib).

Desactive si SMTP_HOST est vide : la plateforme fonctionne alors sans e-mails
(notifications et mot de passe oublie indisponibles).
"""

from __future__ import annotations

import logging
import smtplib
from email.mime.text import MIMEText
from email.utils import formataddr

from domain.ports.email_sender_port import EmailSenderPort

logger = logging.getLogger("cloudit.mail")


class SmtpEmailSender(EmailSenderPort):
    def __init__(
        self,
        host: str,
        port: int,
        user: str,
        password: str,
        sender: str,
        use_tls: bool = True,
    ) -> None:
        self._host = host
        self._port = port
        self._user = user
        self._password = password
        self._sender = sender or user
        self._use_tls = use_tls

    def is_enabled(self) -> bool:
        return bool(self._host)

    def send(self, to: str, subject: str, body: str) -> None:
        if not self.is_enabled():
            raise RuntimeError("SMTP non configure (SMTP_HOST vide)")
        message = MIMEText(body, "plain", "utf-8")
        message["Subject"] = subject
        message["From"] = formataddr(("ClouDIT - DIT", self._sender))
        message["To"] = to

        with smtplib.SMTP(self._host, self._port, timeout=20) as smtp:
            if self._use_tls:
                smtp.starttls()
            if self._user:
                smtp.login(self._user, self._password)
            smtp.sendmail(self._sender, [to], message.as_string())
        logger.info("E-mail envoye a %s (%s)", to, subject)
