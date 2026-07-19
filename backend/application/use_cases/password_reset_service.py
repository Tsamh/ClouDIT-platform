"""
Use case : mot de passe oublie (reinitialisation par code e-mail).

Securite :
- reponse NEUTRE : on ne revele jamais si un e-mail est inscrit ou non ;
- code a 6 chiffres genere aleatoirement (module secrets), stocke UNIQUEMENT
  hache (bcrypt), valable 15 minutes, 5 tentatives maximum ;
- un nouveau code remplace l'ancien ; le code est detruit apres usage ;
- le nouveau mot de passe respecte les memes regles qu'a l'inscription.
"""

from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone

from application.use_cases.register_user import _password_problems
from domain.errors import ValidationError
from domain.ports.email_sender_port import EmailSenderPort
from domain.ports.password_hasher_port import PasswordHasherPort
from domain.ports.password_reset_port import PasswordResetPort
from domain.ports.user_repository_port import UserRepositoryPort

_CODE_TTL_MINUTES = 15
_MAX_ATTEMPTS = 5


class PasswordResetService:
    def __init__(
        self,
        users: UserRepositoryPort,
        resets: PasswordResetPort,
        hasher: PasswordHasherPort,
        mailer: EmailSenderPort,
    ) -> None:
        self.users = users
        self.resets = resets
        self.hasher = hasher
        self.mailer = mailer

    def request_code(self, email: str) -> None:
        """Envoie un code si le compte existe. Ne revele rien a l'appelant."""
        email = (email or "").strip().lower()
        user = self.users.get_by_email(email)
        if user is None or not self.mailer.is_enabled():
            return  # reponse neutre : aucune difference observable

        code = f"{secrets.randbelow(1_000_000):06d}"
        expires = datetime.now(timezone.utc) + timedelta(minutes=_CODE_TTL_MINUTES)
        self.resets.save_code(user.id, self.hasher.hash(code), expires)

        self.mailer.send(
            to=user.email,
            subject="ClouDIT — Code de réinitialisation de votre mot de passe",
            body=(
                f"Bonjour {user.username},\n\n"
                f"Vous avez demandé la réinitialisation de votre mot de passe ClouDIT.\n\n"
                f"Votre code de confirmation : {code}\n\n"
                f"Ce code est valable {_CODE_TTL_MINUTES} minutes. Si vous n'êtes pas à\n"
                f"l'origine de cette demande, ignorez simplement ce message : votre mot\n"
                f"de passe reste inchangé.\n\n"
                f"— L'équipe ClouDIT, Dakar Institute of Technology"
            ),
        )

    def confirm(self, email: str, code: str, new_password: str) -> None:
        email = (email or "").strip().lower()
        generic = ValidationError("Code invalide ou expiré")

        user = self.users.get_by_email(email)
        if user is None:
            raise generic
        entry = self.resets.get(user.id)
        if entry is None:
            raise generic

        now = datetime.now(timezone.utc)
        if entry["expires_at"] < now or entry["attempts"] >= _MAX_ATTEMPTS:
            self.resets.delete(user.id)
            raise generic

        if not self.hasher.verify(str(code or ""), entry["code_hash"]):
            self.resets.increment_attempts(user.id)
            raise generic

        problems = _password_problems(new_password or "")
        if problems:
            raise ValidationError("Mot de passe trop faible : " + " ; ".join(problems))

        self.users.update_password(user.id, self.hasher.hash(new_password))
        self.resets.delete(user.id)
