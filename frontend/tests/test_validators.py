import unittest

from utils.validators import has_login_credentials, validate_signup


class ValidatorTests(unittest.TestCase):
    def test_signup_required_fields(self):
        self.assertEqual(
            validate_signup("", "person@example.test", "password1", "password1"),
            "required",
        )

    def test_signup_password_confirmation(self):
        self.assertEqual(
            validate_signup(
                "Person",
                "person@example.test",
                "password1",
                "different",
            ),
            "password_mismatch",
        )

    def test_signup_password_minimum(self):
        self.assertEqual(
            validate_signup("Person", "person@example.test", "short", "short"),
            "password_short",
        )

    def test_signup_valid_values(self):
        self.assertIsNone(
            validate_signup(
                "Person",
                "person@example.test",
                "password1",
                "password1",
            )
        )

    def test_login_credentials_require_email_and_password(self):
        self.assertFalse(has_login_credentials("  ", "password1"))
        self.assertFalse(has_login_credentials("person@example.test", ""))
        self.assertTrue(has_login_credentials("person@example.test", "p"))


if __name__ == "__main__":
    unittest.main()
