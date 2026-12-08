"""Kiểm lõi session; không thay test API/session database."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from backend.services.auth_service import (
    csrf_is_valid, hash_session_token, new_session, origin_is_valid, session_is_valid,
)


class AuthServiceTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 8, tzinfo=timezone.utc)
        self.session = new_session(self.now)

    def valid(self, token=None, **changes):
        args = dict(expires_at=self.session.expires_at, now=self.now,
                    revoked_at=None, user_active=True)
        args.update(changes)
        return session_is_valid(self.session.token if token is None else token,
                                self.session.token_hash, **args)

    def test_session_secrets_and_expiry(self):
        other = new_session(self.now)
        self.assertNotEqual(self.session.token, other.token)
        self.assertNotEqual(self.session.csrf_token, other.csrf_token)
        self.assertEqual(hash_session_token(self.session.token), self.session.token_hash)
        self.assertEqual(self.now + timedelta(hours=8), self.session.expires_at)
        self.assertTrue(self.valid())

    def test_rejects_expiry_revocation_inactive_and_wrong_token(self):
        self.assertFalse(self.valid(now=self.session.expires_at))
        self.assertFalse(self.valid(revoked_at=self.now))
        self.assertFalse(self.valid(user_active=False))
        self.assertFalse(self.valid(token="wrong"))
        self.assertFalse(self.valid(expires_at=datetime(2026, 12, 8)))

    def test_csrf_and_origin(self):
        token = self.session.csrf_token
        self.assertTrue(csrf_is_valid(token, token))
        self.assertFalse(csrf_is_valid("", ""))
        self.assertFalse(csrf_is_valid("other", token))
        self.assertTrue(origin_is_valid(None, "https://example.org"))
        self.assertTrue(origin_is_valid("https://example.org", "https://example.org"))
        self.assertFalse(origin_is_valid("https://evil.example", "https://example.org"))

    def test_naive_timestamp_cannot_create_session(self):
        with self.assertRaises(ValueError):
            new_session(datetime(2026, 12, 8))
