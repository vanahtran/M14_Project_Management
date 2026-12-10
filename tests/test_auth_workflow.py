from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from backend.services.auth_workflow import (
    Argon2PasswordVerifier, AuthError, Session, User, authenticate, authorize_mutation, login, logout,
    require_reviewer,
)


class Repository:
    def __init__(self):
        self.user = User(1, "user", "User", "reviewer", "password-hash", True)
        self.session = None

    def find_user(self, username):
        return self.user if username == self.user.username else None

    def create_session(self, user_id, token_hash, csrf_token, created_at, expires_at):
        self.session = Session(self.user, token_hash, csrf_token, expires_at, None)

    def find_session(self, token_hash):
        return self.session if self.session and self.session.token_hash == token_hash else None

    def revoke_session(self, token_hash, now):
        self.session = replace(self.session, revoked_at=now)


class Verifier:
    def __init__(self):
        self.hashes = []

    def verify(self, password_hash, password):
        self.hashes.append(password_hash)
        return password_hash == "password-hash" and password == "correct"


class AuthWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repository()
        self.verifier = Verifier()
        self.now = datetime.now(timezone.utc)

    def test_login_authenticate_csrf_and_logout(self):
        result = login(self.repo, self.verifier, "user", "correct", self.now,
                       dummy_hash="dummy-hash")
        self.assertFalse(hasattr(result.user, "password_hash"))
        self.assertNotEqual(result.token, self.repo.session.token_hash)
        session = authenticate(self.repo, result.token, self.now)
        authorize_mutation(session, result.csrf_token, "https://example.test",
                           "https://example.test")
        require_reviewer(session)
        with self.assertRaises(AuthError):
            authorize_mutation(session, "bad", None, "https://example.test")
        logout(self.repo, session, self.now)
        with self.assertRaises(AuthError):
            authenticate(self.repo, result.token, self.now)

    def test_missing_user_still_runs_password_verification(self):
        with self.assertRaises(AuthError) as ctx:
            login(self.repo, self.verifier, "unknown", "x", self.now, dummy_hash="dummy-hash")
        self.assertEqual("INVALID_CREDENTIALS", ctx.exception.code)
        self.assertEqual(["dummy-hash"], self.verifier.hashes)

    def test_inactive_user_cannot_login(self):
        self.repo.user = replace(self.repo.user, is_active=False)
        with self.assertRaises(AuthError):
            login(self.repo, self.verifier, "user", "correct", self.now, dummy_hash="dummy-hash")

    def test_password_verifier_accepts_only_argon2id(self):
        from argon2 import PasswordHasher, Type
        verifier = Argon2PasswordVerifier()
        hasher = PasswordHasher(time_cost=1, memory_cost=1024, parallelism=1)
        hashed = hasher.hash("correct")
        self.assertTrue(verifier.verify(hashed, "correct"))
        self.assertFalse(verifier.verify(hashed, "wrong"))
        self.assertFalse(verifier.verify("not-a-hash", "correct"))
        argon2i = PasswordHasher(time_cost=1, memory_cost=1024, parallelism=1,
                                 type=Type.I).hash("correct")
        self.assertFalse(verifier.verify(argon2i, "correct"))
