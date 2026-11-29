"""Tests methods in models module"""

import unittest

from aind_active_directory_service_server.models import HealthCheck, UserInfo


class TestHealthCheck(unittest.TestCase):
    """Tests for HealthCheck class"""

    def test_constructor(self):
        """Basic test for class constructor"""

        health_check = HealthCheck()
        self.assertEqual("OK", health_check.status)


class TestUserInfo(unittest.TestCase):
    """Tests for UserInfo class"""

    def test_constructor(self):
        """Basic test for class constructor"""

        user_info = UserInfo(
            username="jdoe",
            full_name="Jane Doe",
            email="jane.doe@example.com",
        )
        self.assertEqual("jdoe", user_info.username)


if __name__ == "__main__":
    unittest.main()
