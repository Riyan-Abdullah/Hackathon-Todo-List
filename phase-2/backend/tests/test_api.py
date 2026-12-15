"""
Integration tests for Phase II FastAPI + SQLModel backend.
Covers health/readiness probes, security headers, production secret checks,
rate limiting, JWT registration/login, strict task ownership isolation,
validation rules, and bulk task operations.
"""

from pathlib import Path
import sys
import tempfile
import unittest

from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import DEV_DEFAULT_SECRET, Settings
from app.core.database import build_engine, get_session
from app.core.rate_limit import SlidingWindowRateLimiter
from app.main import app, auth_limiter


class TestPhase2API(unittest.TestCase):
    """End-to-end API contract tests against an isolated SQLite database."""

    def setUp(self) -> None:
        auth_limiter.reset()
        self._tmpdir = tempfile.TemporaryDirectory()
        db_file = Path(self._tmpdir.name) / "test_phase2.db"
        self.engine = build_engine(f"sqlite:///{db_file.as_posix()}")
        SQLModel.metadata.create_all(self.engine)

        def override_get_session():
            with Session(self.engine) as session:
                yield session

        app.dependency_overrides[get_session] = override_get_session
        self.client = TestClient(app)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()
        self.engine.dispose()
        self._tmpdir.cleanup()

    def _register_and_headers(self, email: str, name: str, password: str = "secret123") -> dict[str, str]:
        resp = self.client.post(
            "/api/auth/register",
            json={"email": email, "full_name": name, "password": password},
        )
        self.assertEqual(resp.status_code, 201, resp.text)
        token = resp.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_health_ready_and_security_headers(self) -> None:
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        body = health.json()
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["phase"], "phase-2")
        self.assertIn("X-Request-ID", health.headers)
        self.assertEqual(health.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(health.headers.get("X-Frame-Options"), "DENY")

        ready = self.client.get("/ready")
        self.assertEqual(ready.status_code, 200)
        self.assertEqual(ready.json()["status"], "ready")

    def test_production_secret_safety_and_rate_limiter(self) -> None:
        unsafe = Settings(environment="production", jwt_secret_key=DEV_DEFAULT_SECRET)
        with self.assertRaises(RuntimeError):
            unsafe.validate_production_safety()

        short = Settings(environment="production", jwt_secret_key="too-short")
        with self.assertRaises(RuntimeError):
            short.validate_production_safety()

        safe = Settings(environment="production", jwt_secret_key="a" * 32)
        safe.validate_production_safety()

        limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=60)
        self.assertEqual(limiter.allow("1.2.3.4")[0], True)
        self.assertEqual(limiter.allow("1.2.3.4")[0], True)
        allowed, retry_after = limiter.allow("1.2.3.4")
        self.assertFalse(allowed)
        self.assertGreaterEqual(retry_after, 1)

    def test_auth_flow_and_unauthorized_guard(self) -> None:
        self.assertEqual(self.client.get("/api/tasks").status_code, 401)

        headers = self._register_and_headers("alice@example.com", "Alice")
        me = self.client.get("/api/auth/me", headers=headers)
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["email"], "alice@example.com")

        dup = self.client.post(
            "/api/auth/register",
            json={"email": "alice@example.com", "full_name": "Alice 2", "password": "secret123"},
        )
        self.assertEqual(dup.status_code, 409)

        bad_login = self.client.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "wrong-password"},
        )
        self.assertEqual(bad_login.status_code, 401)

        good_login = self.client.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "secret123"},
        )
        self.assertEqual(good_login.status_code, 200)
        self.assertIn("access_token", good_login.json())

    def test_task_crud_ownership_isolation_and_bulk_ops(self) -> None:
        alice_headers = self._register_and_headers("alice@example.com", "Alice")
        bob_headers = self._register_and_headers("bob@example.com", "Bob")

        bad_task = self.client.post(
            "/api/tasks",
            headers=alice_headers,
            json={"title": "   ", "priority": "high"},
        )
        self.assertEqual(bad_task.status_code, 422)

        t1 = self.client.post(
            "/api/tasks",
            headers=alice_headers,
            json={
                "title": "Finish Phase 2",
                "description": "FastAPI + Next.js",
                "priority": "high",
                "due_date": "2020-01-01",
                "category": "Work",
            },
        )
        self.assertEqual(t1.status_code, 201)
        t1_id = t1.json()["id"]

        t2 = self.client.post(
            "/api/tasks",
            headers=alice_headers,
            json={"title": "Buy coffee", "priority": "low"},
        )
        self.assertEqual(t2.status_code, 201)

        bob_list = self.client.get("/api/tasks", headers=bob_headers)
        self.assertEqual(bob_list.status_code, 200)
        self.assertEqual(bob_list.json()["tasks"], [])

        self.assertEqual(
            self.client.patch(f"/api/tasks/{t1_id}/complete", headers=bob_headers).status_code,
            404,
        )
        self.assertEqual(
            self.client.put(
                f"/api/tasks/{t1_id}",
                headers=bob_headers,
                json={"title": "Hijacked"},
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.delete(f"/api/tasks/{t1_id}", headers=bob_headers).status_code,
            404,
        )

        alice_list = self.client.get("/api/tasks", headers=alice_headers).json()
        self.assertEqual(alice_list["stats"], {"total": 2, "completed": 0, "incomplete": 2, "overdue": 1})

        upd = self.client.put(
            f"/api/tasks/{t1_id}",
            headers=alice_headers,
            json={"title": "Ship Phase 2", "priority": "medium", "due_date": ""},
        )
        self.assertEqual(upd.status_code, 200)
        self.assertEqual(upd.json()["title"], "Ship Phase 2")

        comp = self.client.patch(f"/api/tasks/{t1_id}/complete", headers=alice_headers)
        self.assertEqual(comp.status_code, 200)
        self.assertTrue(comp.json()["completed"])

        incomp = self.client.patch(f"/api/tasks/{t1_id}/incomplete", headers=alice_headers)
        self.assertEqual(incomp.status_code, 200)
        self.assertFalse(incomp.json()["completed"])

        mark_all = self.client.post("/api/tasks/mark-all-complete", headers=alice_headers)
        self.assertEqual(mark_all.status_code, 200)
        self.assertEqual(mark_all.json()["updated"], 2)

        clear_done = self.client.post("/api/tasks/clear-completed", headers=alice_headers)
        self.assertEqual(clear_done.status_code, 200)
        self.assertEqual(clear_done.json()["cleared"], 2)

        final_list = self.client.get("/api/tasks", headers=alice_headers).json()
        self.assertEqual(final_list["stats"]["total"], 0)
