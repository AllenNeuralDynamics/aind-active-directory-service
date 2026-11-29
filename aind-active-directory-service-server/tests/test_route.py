"""Test routes"""

import asyncio
from unittest.mock import DEFAULT, MagicMock

import pytest
from fastapi.testclient import TestClient


class TestHealthcheckRoute:
    """Test healthcheck responses."""

    def test_get_health(self, client: TestClient):
        """Tests a good response"""
        response = client.get("/healthcheck")
        assert 200 == response.status_code
        assert "OK" == response.json()["status"]


class TestUserInfoRoute:
    """Test user_info responses."""

    def test_get_user_info(
        self, client: TestClient, mock_ad_domain: MagicMock
    ):
        """Tests the user is looked up with the configured credentials and
        returned"""
        response = client.get("/user_info/jdoe")
        assert 200 == response.status_code
        assert {
            "username": "jdoe",
            "full_name": "Jane Doe",
            "email": "jane.doe@example.com",
        } == response.json()
        mock_ad_domain.assert_called_once_with("example_domain")
        ad_session = mock_ad_domain.return_value.create_session_as_user
        ad_session.assert_called_once_with(
            "example_username", "example_password"
        )
        ad_session.return_value.find_user_by_name.assert_called_once_with(
            "jdoe", attributes_to_lookup=["mail"]
        )

    def test_get_user_info_runs_off_event_loop(
        self, client: TestClient, mock_ad_domain: MagicMock
    ):
        """Tests the blocking Active Directory calls run in a worker thread,
        not on the event loop"""
        running_loops = []

        def record_running_loop(*args):
            """Record the event loop running in this thread, if any"""
            try:
                running_loops.append(asyncio.get_running_loop())
            except RuntimeError:
                running_loops.append(None)
            return DEFAULT

        mock_ad_domain.side_effect = record_running_loop
        response = client.get("/user_info/jdoe")
        assert 200 == response.status_code
        assert [None] == running_loops

    def test_get_user_info_not_found(
        self, client: TestClient, mock_ad_domain: MagicMock
    ):
        """Tests a 404 response when the user is not found"""
        ad_session = mock_ad_domain.return_value.create_session_as_user
        ad_session.return_value.find_user_by_name.return_value = None
        response = client.get("/user_info/nobody")
        assert 404 == response.status_code
        assert (
            "User nobody not found in the institute Active Directory"
            == response.json()["detail"]
        )


if __name__ == "__main__":
    pytest.main([__file__])
