"""Database model and persistence operations for customer accounts."""

import re

from service import db


_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_MUTABLE_FIELDS = {"name", "email", "phone_number", "disabled"}


class Account(db.Model):
    """A customer account and its contact details."""

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(254), nullable=False, unique=True, index=True)
    phone_number = db.Column(db.String(32), nullable=True)
    disabled = db.Column(db.Boolean, nullable=False, default=False)

    def serialize(self):
        """Return this account as a JSON-serializable dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone_number": self.phone_number,
            "disabled": self.disabled,
        }

    def deserialize(self, data):
        """Validate and apply account fields from a JSON object."""
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")

        unknown_fields = set(data) - _MUTABLE_FIELDS
        if unknown_fields:
            raise ValueError(
                "Unknown field(s): " + ", ".join(sorted(unknown_fields))
            )

        if "name" in data:
            name = data["name"]
            if not isinstance(name, str) or not name.strip():
                raise ValueError("name must be a non-empty string.")
            if len(name.strip()) > 120:
                raise ValueError("name must be at most 120 characters.")
            self.name = name.strip()

        if "email" in data:
            email = data["email"]
            if (
                not isinstance(email, str)
                or len(email) > 254
                or not _EMAIL_PATTERN.fullmatch(email.strip())
            ):
                raise ValueError("email must be a valid email address.")
            self.email = email.strip().lower()

        if "phone_number" in data:
            phone_number = data["phone_number"]
            if phone_number is not None and not isinstance(phone_number, str):
                raise ValueError("phone_number must be a string or null.")
            if phone_number is not None and len(phone_number) > 32:
                raise ValueError("phone_number must be at most 32 characters.")
            self.phone_number = phone_number

        if "disabled" in data:
            if not isinstance(data["disabled"], bool):
                raise ValueError("disabled must be a boolean.")
            self.disabled = data["disabled"]

        return self

    @classmethod
    def create(cls, data):
        """Validate, persist, and return a new account."""
        account = cls()
        account.deserialize(data)
        if not account.name or not account.email:
            raise ValueError("name and email are required.")
        db.session.add(account)
        db.session.commit()
        return account

    @classmethod
    def read(cls, account_id):
        """Return an account by ID, or None when it does not exist."""
        return db.session.get(cls, account_id)

    def update(self, data):
        """Validate and persist changes to this account."""
        self.deserialize(data)
        db.session.commit()
        return self

    def delete(self):
        """Delete this account from the database."""
        db.session.delete(self)
        db.session.commit()
