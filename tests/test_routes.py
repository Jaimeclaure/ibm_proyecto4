"""HTTP tests for the customer accounts API."""

import unittest

from service import create_app, db


class AccountRoutesTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(
            {
                "TESTING": True,
                "SQLALCHEMY_DATABASE_URI": "sqlite://",
            }
        )
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def create_account(self, **overrides):
        payload = {"name": "Grace Hopper", "email": "grace@example.com"}
        payload.update(overrides)
        return self.client.post("/api/accounts", json=payload)

    def test_create_list_read_update_delete_account(self):
        created = self.create_account(phone_number="555-0110")
        self.assertEqual(201, created.status_code)
        account = created.get_json()
        account_id = account["id"]
        self.assertEqual("Grace Hopper", account["name"])

        listed = self.client.get("/api/accounts")
        self.assertEqual(200, listed.status_code)
        self.assertEqual([account], listed.get_json())

        fetched = self.client.get("/api/accounts/{}".format(account_id))
        self.assertEqual(200, fetched.status_code)
        self.assertEqual(account, fetched.get_json())

        updated = self.client.put(
            "/api/accounts/{}".format(account_id),
            json={"name": "Grace Brewster", "disabled": True},
        )
        self.assertEqual(200, updated.status_code)
        self.assertEqual("Grace Brewster", updated.get_json()["name"])
        self.assertTrue(updated.get_json()["disabled"])

        deleted = self.client.delete("/api/accounts/{}".format(account_id))
        self.assertEqual(204, deleted.status_code)
        self.assertEqual(b"", deleted.data)
        self.assertEqual(
            404, self.client.get("/api/accounts/{}".format(account_id)).status_code
        )

    def test_invalid_input_and_duplicate_email_return_client_errors(self):
        invalid = self.create_account(email="invalid")
        self.assertEqual(400, invalid.status_code)
        self.assertIn("error", invalid.get_json())

        self.assertEqual(201, self.create_account().status_code)
        duplicate = self.create_account(name="Another customer")
        self.assertEqual(409, duplicate.status_code)

    def test_missing_resources_and_non_json_body(self):
        self.assertEqual(404, self.client.get("/api/accounts/999").status_code)
        self.assertEqual(404, self.client.put("/api/accounts/999", json={}).status_code)
        self.assertEqual(404, self.client.delete("/api/accounts/999").status_code)
        self.assertEqual(400, self.client.post("/api/accounts", data="not json").status_code)

    def test_health_endpoint_and_security_headers(self):
        response = self.client.get("/health")
        self.assertEqual({"status": "ok"}, response.get_json())
        self.assertIn("X-Content-Type-Options", response.headers)

    def test_cors_allows_configured_origin_and_rejects_other_origins(self):
        allowed = self.client.get(
            "/api/accounts", headers={"Origin": "http://localhost:3000"}
        )
        self.assertEqual(
            "http://localhost:3000",
            allowed.headers.get("Access-Control-Allow-Origin"),
        )

        rejected = self.client.get(
            "/api/accounts", headers={"Origin": "https://untrusted.example"}
        )
        self.assertIsNone(rejected.headers.get("Access-Control-Allow-Origin"))


if __name__ == "__main__":
    unittest.main()
