"""Startup test that imports the real app with its real dependencies.

Run inside the app's environment, from backend/:
    pipenv run python -m unittest discover -s tests

It catches import errors such as a missing module, which crash the server
at startup. It makes no model calls.
"""

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class AppStartupTests(unittest.TestCase):
    def setUp(self):
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
            from semantiq.app import app
        self.client = app.test_client()

    def test_ping(self):
        response = self.client.get("/ping")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_data(as_text=True), "pong")

    def test_serves_todays_puzzle(self):
        response = self.client.get("/get_puzzle")

        self.assertEqual(response.status_code, 200)
        self.assertIn("groupPos", response.get_json())
        response.close()


if __name__ == "__main__":
    unittest.main()
