"""Tests configs module"""

import os
import unittest
from unittest.mock import patch

from aind_active_directory_service_server.configs import Settings


class TestSettings(unittest.TestCase):
    """Test methods in Settings Class"""

    @patch.dict(
        os.environ,
        {
            "AD_DOMAIN": "example.com",
            "AD_USERNAME": "user",
            "AD_PASSWORD": "password",
        },
        clear=True,
    )
    def test_get_settings(self):
        """Tests settings can be set via env vars"""
        settings = Settings()
        expected_settings = Settings(
            domain="example.com", username="user", password="password"
        )
        self.assertEqual(expected_settings, settings)
        self.assertIsNone(settings.redis_url)


if __name__ == "__main__":
    unittest.main()
