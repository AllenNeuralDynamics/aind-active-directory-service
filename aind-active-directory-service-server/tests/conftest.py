"""Set up fixtures to be used across all test modules."""

from typing import Any, Generator
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from pydantic import RedisDsn

from aind_active_directory_service_server.configs import settings

patch(
    "fastapi_cache.decorator.cache", lambda *args, **kwargs: lambda f: f
).start()


@pytest.fixture(scope="session")
def client() -> Generator[TestClient, Any, None]:
    """Creating a client for testing purposes. ADDomain is mocked, so no
    Active Directory server is contacted at startup."""

    # Import moved to be able to mock cache
    from aind_active_directory_service_server.main import app

    with patch("aind_active_directory_service_server.main.ADDomain"):
        with TestClient(app) as c:
            yield c


@pytest.fixture()
def mock_ad_domain(client: TestClient) -> Generator[MagicMock, Any, None]:
    """The app's mocked AD domain. Its session finds the user jdoe by
    default. Reset after each test, since the client is shared."""
    domain = client.app.state.ad_domain
    domain.reset_mock(return_value=True, side_effect=True)
    ad_session = domain.create_session_as_user
    ad_session.return_value.find_user_by_name.return_value = MagicMock(
        samaccount_name="jdoe",
        common_name="Jane Doe",
        all_attributes={"mail": "jane.doe@example.com"},
    )
    yield domain
    domain.reset_mock(return_value=True, side_effect=True)


@pytest.fixture(scope="function")
def client_with_redis() -> Generator[TestClient, Any, None]:
    """Creating a client when settings have a redis_url. Only used in one test
    to verify the lifespan method in main is called correctly."""

    # Import moved to be able to mock cache
    from aind_active_directory_service_server.main import app

    settings_with_redis = settings.model_copy(
        update={"redis_url": RedisDsn("redis://example.com:1234")}, deep=True
    )
    with (
        patch(
            "aind_active_directory_service_server.main.settings",
            settings_with_redis,
        ),
        patch(
            "aind_active_directory_service_server.main.from_url",
            return_value=None,
        ),
        patch(
            "aind_active_directory_service_server.main.RedisBackend",
            return_value=None,
        ),
        patch("aind_active_directory_service_server.main.ADDomain"),
    ):
        with TestClient(app) as c:
            yield c
