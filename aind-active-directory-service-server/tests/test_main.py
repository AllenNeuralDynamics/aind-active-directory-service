"""Module to test main app"""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from pydantic import RedisDsn
from redis.asyncio.retry import Retry
from redis.exceptions import ConnectionError, TimeoutError

from aind_active_directory_service_server.configs import settings
from aind_active_directory_service_server.main import app


class TestMain:
    """Tests app endpoints"""

    @patch("aind_active_directory_service_server.main.RedisBackend")
    @patch("aind_active_directory_service_server.main.from_url")
    def test_app_with_redis(
        self, mock_from_url: MagicMock, mock_redis_backend: MagicMock
    ):
        """Tests the Redis client is created with timeouts and retries
        when redis_url is set."""
        settings_with_redis = settings.model_copy(
            update={"redis_url": RedisDsn("redis://example.com:1234")}
        )
        with (
            patch(
                "aind_active_directory_service_server.main.settings",
                settings_with_redis,
            ),
            TestClient(app) as c,
        ):
            response = c.get("/healthcheck")
        assert 200 == response.status_code
        kwargs = mock_from_url.call_args.kwargs
        assert kwargs["socket_timeout"] == 5
        assert kwargs["socket_connect_timeout"] == 5
        assert kwargs["health_check_interval"] == 30
        assert isinstance(kwargs["retry"], Retry)
        assert kwargs["retry_on_error"] == [ConnectionError, TimeoutError]

    def test_get_healthcheck(self, client):
        """Tests healthcheck"""
        response = client.get("/healthcheck")
        assert 200 == response.status_code

    def test_get_length(self, client, mock_get_example_response):
        """Tests content route length"""
        response = client.get("/length")
        expected_json = {"info": "1244", "arg": "length"}
        assert expected_json == response.json()
        assert 200 == response.status_code

    def test_get_raw(self, client, mock_get_example_response):
        """Tests content route length"""
        response = client.get("/raw")
        assert 200 == response.status_code


if __name__ == "__main__":
    pytest.main([__file__])
