"""Module to test main app"""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from redis.asyncio.retry import Retry
from redis.exceptions import ConnectionError, TimeoutError


class TestMain:
    """Tests app endpoints"""

    def test_get_healthcheck(self, client: TestClient):
        """Tests healthcheck"""
        response = client.get("/healthcheck")
        assert 200 == response.status_code

    def test_app_with_redis(self, client_with_redis: TestClient):
        """Tests client is instantiated correctly when redis_url set."""
        from aind_active_directory_service_server import main

        response = client_with_redis.get("/healthcheck")
        assert 200 == response.status_code
        kwargs = main.from_url.call_args.kwargs
        assert kwargs["socket_timeout"] == 5
        assert kwargs["socket_connect_timeout"] == 5
        assert kwargs["health_check_interval"] == 30
        assert isinstance(kwargs["retry"], Retry)
        assert kwargs["retry_on_error"] == [ConnectionError, TimeoutError]

    @patch("aind_active_directory_service_server.main.ADDomain")
    def test_app_shares_ad_domain(self, mock_ad_domain: MagicMock):
        """Tests the AD domain is created once at startup, without
        discovering Kerberos servers, and shared through the app state."""
        from aind_active_directory_service_server.main import app

        with TestClient(app):
            assert mock_ad_domain.return_value is app.state.ad_domain
        mock_ad_domain.assert_called_once_with(
            "example_domain", discover_kerberos_servers=False
        )

    def test_app_with_in_memory_cache(self, client: TestClient):
        """Tests client is instantiated correctly when redis_url None."""
        response = client.get("/healthcheck")
        assert 200 == response.status_code

    def test_operation_ids_are_route_names(self, client: TestClient):
        """Tests the OpenAPI operation ids, which the generated clients use
        as method names, are the route function names."""
        from aind_active_directory_service_server.route import router

        paths = client.get("/openapi.json").json()["paths"]
        operation_ids = {
            op["operationId"]
            for path in paths.values()
            for op in path.values()
        }
        assert operation_ids == {
            r.name for r in router.routes if isinstance(r, APIRoute)
        }


if __name__ == "__main__":
    pytest.main([__file__])
