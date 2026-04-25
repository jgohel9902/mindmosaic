# Testing Strategy — MindMosaic

## Levels

The test suite is organised into three concentric levels: pure unit tests for services that have no FastAPI or database dependencies, integration tests that exercise routers through `httpx.TestClient` against an in-memory SQLite database, and a small set of smoke tests that hit the public health and crisis-resources endpoints to catch deployment misconfigurations.

## Fixtures

`conftest.py` defines two fixtures. The `client` fixture builds a fresh in-memory SQLite engine, creates all tables, overrides FastAPI's `get_db` dependency to point at this engine, and yields a `TestClient`. The `auth_client` fixture builds on `client` by registering and logging in a test user, then attaching the resulting JWT to the client's default headers — every test that needs auth simply asks for `auth_client` and proceeds.

Per-test isolation is enforced by giving each test a brand-new in-memory database. There is no shared state between tests, no `setUp/tearDown` to maintain, and no risk of flaky cross-test pollution.

## What we test

The auth tests cover the full registration and login flow including duplicate emails, short passwords, wrong passwords, and the requirement that protected routes reject unauthenticated traffic. The journal tests cover create, list, get, and delete, with explicit cross-user isolation tests that prove user A cannot see user B's entries. The sentiment tests verify VADER returns positive scores for positive text, negative scores for negative text, and zero for empty input. The crisis tests verify the keyword detector flags acutely concerning phrases and ignores benign mentions like "killer good". The insights tests cover streak counting, the streak break on a one-day gap, tag impact ranking with minimum-occurrence filtering, daily mood-trend bucketing, and the empty-state response for a brand-new user.

## Running locally

From the project root:

```
pip install -r backend/requirements.txt
pytest
```

For a single file: `pytest tests/test_journal.py`. For one test: `pytest tests/test_journal.py::test_crisis_flag_set_when_language_present`. To see coverage, install `pytest-cov` and run `pytest --cov=backend/app`.

## CI

GitHub Actions runs `ruff check .` and `pytest` on every push and pull request to `main`. The matrix is currently single-version (Python 3.11) but is structured so a 3.12 row can be added in one line.

## Future test work

The current suite is heavy on backend logic. A v1.1 milestone is to add Playwright end-to-end tests that drive the actual browser through register, login, write entry, and read insights — this would catch JS regressions that backend-only tests miss. We would also add a load test (locust or k6) once we have a multi-user deployment to validate NFR-1.
