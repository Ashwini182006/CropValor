import unittest
from unittest.mock import patch

from services.api_client import request
from services.auth_service import get_current_user
from services.dashboard_service import extract_analyses


class ApiClientTests(unittest.TestCase):
    def test_extracts_analysis_records_from_supported_payloads(self):
        records = [{"id": 1}]

        self.assertEqual(extract_analyses(records), records)
        self.assertEqual(extract_analyses({"data": records}), records)
        self.assertEqual(
            extract_analyses({"data": {"history": records}}),
            records,
        )
        self.assertEqual(extract_analyses({"data": "invalid"}), [])

    @patch("services.api_client.requests.request")
    def test_forwards_request_arguments_and_returns_response(self, send):
        response = object()
        send.return_value = response

        result = request(
            "GET",
            "http://example.test/resource",
            headers={"Authorization": "Bearer token"},
            timeout=7,
        )

        self.assertIs(result, response)
        send.assert_called_once_with(
            "GET",
            "http://example.test/resource",
            headers={"Authorization": "Bearer token"},
            timeout=7,
        )

    @patch("services.auth_service.request")
    def test_current_user_service_uses_the_given_endpoint(self, send):
        response = object()
        send.return_value = response
        headers = {"Authorization": "Bearer token"}

        result = get_current_user(
            "http://localhost:8000/api/auth/me",
            headers=headers,
            timeout=15,
        )

        self.assertIs(result, response)
        send.assert_called_once_with(
            "GET",
            "http://localhost:8000/api/auth/me",
            headers=headers,
            timeout=15,
        )

    @patch("services.api_client.requests.request")
    def test_propagates_request_errors(self, send):
        import requests

        send.side_effect = requests.Timeout("timed out")

        with self.assertRaises(requests.Timeout):
            request("GET", "http://example.test/resource")


if __name__ == "__main__":
    unittest.main()
