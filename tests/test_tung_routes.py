"""Factory-level API tests using adapters, not T09 database integration."""
import hashlib
import sys
from io import BytesIO
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from PIL import Image

from backend.routes.auth import create_auth_router
from backend.routes.exports import create_export_router
from backend.routes.reviews import create_review_router
from backend.routes.tung import create_tung_router
from backend.services.review_service import Actor
from test_auth_workflow import Repository as AuthRepo, Verifier
from test_exports import make_release
from test_review_workflow import Repository as ReviewRepo


class RoutesTests(unittest.TestCase):
    def test_composed_routes_require_session_and_csrf(self):
        auth, reviews = AuthRepo(), ReviewRepo()
        app = FastAPI()
        app.include_router(create_tung_router(
            auth_repository=lambda: auth, review_repository=lambda: reviews,
            export_repository=lambda: object(), password_verifier=Verifier(),
            dummy_hash="dummy", app_origin="https://example.test", cookie_secure=False,
        ))
        payload = {"expected_version": 1, "action": "reject", "reason": "reason"}
        with TestClient(app) as client:
            self.assertEqual(401, client.post("/api/cases/1/reviews", json=payload).status_code)
            login = client.post("/api/auth/login", json={"username": "user", "password": "correct"})
            self.assertEqual(200, login.status_code)
            self.assertEqual(403, client.post("/api/cases/1/reviews", json=payload).status_code)
            # The fixture user id is the case creator; server rejects self-review.
            self.assertEqual(403, client.post(
                "/api/cases/1/reviews", json=payload,
                headers={"X-CSRF-Token": login.json()["csrf_token"]},
            ).status_code)
            self.assertEqual([], reviews.writes)

    def test_auth_cookie_csrf_logout(self):
        repo = AuthRepo()
        app = FastAPI()
        app.include_router(create_auth_router(
            lambda: repo, Verifier(), dummy_hash="dummy",
            app_origin="https://example.test", cookie_secure=False,
        ))
        with TestClient(app) as client:
            login = client.post("/auth/login", json={"username": "user", "password": "correct"})
            self.assertEqual(200, login.status_code)
            self.assertNotIn("password_hash", login.json()["user"])
            self.assertIn("httponly", login.headers["set-cookie"].lower())
            self.assertEqual(200, client.get("/auth/me").status_code)
            self.assertEqual(403, client.post("/auth/logout").status_code)
            csrf = login.json()["csrf_token"]
            self.assertEqual(204, client.post("/auth/logout", headers={"X-CSRF-Token": csrf}).status_code)
            self.assertEqual(401, client.get("/auth/me").status_code)

    def test_review_route_and_conflict(self):
        repo = ReviewRepo()
        app = FastAPI()
        app.include_router(create_review_router(
            lambda: repo, lambda: Actor(2, "reviewer"), lambda: object()
        ))
        with TestClient(app) as client:
            payload = {"expected_version": 1, "action": "reject", "reason": "Reason"}
            self.assertEqual(201, client.post("/cases/1/reviews", json=payload).status_code)
            repo.conflict = True
            self.assertEqual(409, client.post("/cases/1/reviews", json=payload).status_code)

    def test_export_formats_and_missing_image(self):
        data = BytesIO()
        Image.new("RGB", (10, 10), "red").save(data, format="PNG")
        raw = data.getvalue()
        release = make_release()
        release["items"][0]["snapshot"]["case"]["attachments"][0]["sha256"] = hashlib.sha256(raw).hexdigest()

        class Repo:
            def get_release(self, release_id):
                return release if release_id == 5 else None

            def load_attachment(self, ref):
                return raw

        app = FastAPI()
        app.include_router(create_export_router(lambda: Repo(), lambda: object()))
        with TestClient(app) as client:
            self.assertEqual(200, client.get("/guideline-releases/5/export").status_code)
            response = client.get("/guideline-releases/5/export?format=pdf")
            self.assertEqual(200, response.status_code)
            self.assertTrue(response.content.startswith(b"%PDF"))
            self.assertEqual(404, client.get("/guideline-releases/6/export").status_code)
            self.assertEqual(422, client.get("/guideline-releases/5/export?format=bad").status_code)
