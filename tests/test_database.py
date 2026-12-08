"""Unit tests for SQLite and mocked Supabase saves (no network required)."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from utils import database

DATA = {
    "id": "6f698801-81ba-4836-b57a-42a044cc8cf4",
    "date": "2027-01-02",
    "time": "15:00",
    "course": "카페 데이트",
    "message": "맛있는 케이크 먹기",
    "created_at": "2026-12-08T09:00:00+09:00",
}


class SaveTests(unittest.TestCase):
    def test_local_sqlite_save_and_idempotence(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(database, "LOCAL_DB", Path(directory) / "data.sqlite"):
                one = database.save_invitation(DATA, {})
                two = database.save_invitation(DATA, {})
                self.assertTrue(one.success)
                self.assertTrue(two.success)
                self.assertEqual(one.backend, "sqlite")
                with sqlite3.connect(database.LOCAL_DB) as conn:
                    count = conn.execute("SELECT COUNT(*) FROM date_invitations").fetchone()[0]
                    self.assertEqual(count, 1)

    def test_supabase_request_uses_server_key_only(self):
        config = {
            "SUPABASE_URL": "https://example.supabase.co",
            "SUPABASE_SECRET_KEY": "sb_secret_TEST_ONLY",
        }
        with patch.object(database.requests, "post") as post:
            post.return_value.raise_for_status.return_value = None
            result = database.save_invitation(DATA, config)
            self.assertTrue(result.success)
            self.assertEqual(result.backend, "supabase")
            args, kwargs = post.call_args
            self.assertIn("/rest/v1/date_invitations", args[0])
            self.assertEqual(kwargs["headers"]["apikey"], config["SUPABASE_SECRET_KEY"])
            self.assertNotIn("Authorization", kwargs["headers"])

    def test_invalid_url_rejected(self):
        config = {
            "SUPABASE_URL": "http://insecure.example.com",
            "SUPABASE_SECRET_KEY": "test",
        }
        result = database.save_invitation(DATA, config)
        self.assertFalse(result.success)
        self.assertEqual(result.backend, "supabase")

    def test_missing_fields_rejected(self):
        result = database.save_invitation({"id": "abc"}, {})
        self.assertFalse(result.success)


if __name__ == "__main__":
    unittest.main()
