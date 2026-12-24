"""Shared pytest fixtures."""

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--db",
        action="store_true",
        default=False,
        help="also run the repository tests against the real MongoDB in MONGODB_URI (.env)",
    )


@pytest.fixture
def settings() -> Settings:
    # _env_file=None: tests never read a developer's local .env
    return Settings(_env_file=None, app_env="test")


@pytest.fixture
def client(settings: Settings) -> TestClient:
    return TestClient(create_app(settings))


@pytest.fixture(autouse=True)
def _rate_limits_in_one_window(monkeypatch: pytest.MonkeyPatch) -> None:
    """The app's per-minute limiters see a frozen clock in tests.

    They count in fixed one-minute windows, so on the real clock a test whose requests
    straddle a minute boundary starts a fresh count and its 429 check fails at random.
    Tests that need time to pass give the limiter their own fake clock.
    """
    from app import main
    from app.core.security import FixedWindowRateLimiter

    class OneWindowLimiter(FixedWindowRateLimiter):
        def __init__(self, clock: Callable[[], float] | None = None) -> None:
            super().__init__(clock or (lambda: 30.0))  # mid-window, never rolls over

    monkeypatch.setattr(main, "FixedWindowRateLimiter", OneWindowLimiter)


@pytest.fixture(autouse=True)
def _fresh_spotify_state() -> None:
    """Each test starts with no cached Spotify searches and no rate-limit block."""
    from app.clients.spotify import reset_shared_state

    reset_shared_state()
