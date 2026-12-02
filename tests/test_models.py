"""Unit tests for Account persistence and validation."""

import unittest

from service import create_app, db
from service.models import Account


class AccountModelTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(
            {
                "TESTING": True,
                "SQLALCHEMY_DATABASE_URI": "sqlite://",
            }
        )
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def test_create_read_serialize_update_and_delete(self):
        account = Account.create(
            {
                "name": "  Ada Lovelace ",
                "email": "ADA@example.com",
                "phone_number": "+1-555-0100",
            }
        )

        self.assertIsNotNone(account.id)
        self.assertEqual("Ada Lovelace", account.name)
        self.assertEqual("ada@example.com", account.email)
        self.assertFalse(account.disabled)
        self.assertEqual(account, Account.read(account.id))
        self.assertEqual(
            {
                "id": account.id,
                "name": "Ada Lovelace",
                "email": "ada@example.com",
                "phone_number": "+1-555-0100",
                "disabled": False,
            },
            account.serialize(),
        )

        account.update({"name": "Ada Byron", "disabled": True})
        self.assertEqual("Ada Byron", Account.read(account.id).name)
        self.assertTrue(Account.read(account.id).disabled)

        account_id = account.id
        account.delete()
        self.assertIsNone(Account.read(account_id))

    def test_deserialize_rejects_invalid_values_and_unknown_fields(self):
        account = Account()
        for data in (
            {"name": " "},
            {"email": "not-an-email"},
            {"disabled": "false"},
            {"unexpected": "value"},
        ):
            with self.subTest(data=data), self.assertRaises(ValueError):
                account.deserialize(data)

    def test_create_requires_name_and_email(self):
        with self.assertRaisesRegex(ValueError, "name and email are required"):
            Account.create({"name": "Ada"})
        db.session.rollback()


if __name__ == "__main__":
    unittest.main()
