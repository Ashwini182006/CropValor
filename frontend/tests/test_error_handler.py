import unittest
from unittest.mock import patch

from utils.error_handler import show_api_error


class ErrorHandlerTests(unittest.TestCase):
    @patch("utils.error_handler.st.error")
    def test_reports_connection_failure(self, show_error):
        show_api_error(None, "updating your name")

        show_error.assert_called_once_with(
            "Unable to connect to the backend while updating your name."
        )

    @patch("utils.error_handler.st.error")
    def test_displays_backend_detail(self, show_error):
        class Response:
            status_code = 400

            @staticmethod
            def json():
                return {"detail": "Invalid profile data"}

        show_api_error(Response(), "updating your name")

        show_error.assert_called_once_with("Invalid profile data")

    @patch("utils.error_handler.st.error")
    def test_formats_validation_details(self, show_error):
        class Response:
            status_code = 422

            @staticmethod
            def json():
                return {"detail": [{"msg": "field required"}, "bad value"]}

        show_api_error(Response(), "saving")

        show_error.assert_called_once_with("field required; bad value")


if __name__ == "__main__":
    unittest.main()
