"""Module to test main app"""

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
