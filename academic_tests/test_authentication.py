
from django.test import TestCase, override_settings
from django.contrib.auth import get_user_model
from django.urls import reverse


User = get_user_model()


@override_settings(
    LOGIN_URL="helpdesk:login",
    SITE_ID=1
)
class AuthenticationTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.password = "AcademicTest2026!"

        cls.user = User.objects.create_user(
            username="academic_staff",
            password=cls.password,
            is_staff=True
        )

    def setUp(self):
        self.login_url = reverse("helpdesk:login")
        self.logout_url = reverse("helpdesk:logout")
        self.dashboard_url = reverse("helpdesk:dashboard")

    # AUTH-001: Valid credentials
    def test_valid_login(self):
        response = self.client.post(
            self.login_url,
            {
                "username": self.user.username,
                "password": self.password,
                "next": self.dashboard_url
            }
        )

        self.assertRedirects(
            response,
            self.dashboard_url,
            fetch_redirect_response=False
        )
        self.assertEqual(
            self.client.session.get("_auth_user_id"),
            str(self.user.pk)
        )

    # AUTH-002: Incorrect password
    def test_invalid_password(self):
        response = self.client.post(
            self.login_url,
            {
                "username": self.user.username,
                "password": "WrongPassword"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            "_auth_user_id", self.client.session
        )

    # AUTH-003: Unknown username
    def test_unknown_user(self):
        response = self.client.post(
            self.login_url,
            {
                "username": "unknown_user",
                "password": self.password
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            "_auth_user_id", self.client.session
        )

    # AUTH-004: Empty password
    def test_empty_password(self):
        response = self.client.post(
            self.login_url,
            {
                "username": self.user.username,
                "password": ""
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            "_auth_user_id", self.client.session
        )

    # AUTH-005: Logout
    def test_logout(self):
        self.client.force_login(self.user)

        self.assertIn(
            "_auth_user_id", self.client.session
        )

        self.client.post(self.logout_url)

        self.assertNotIn(
            "_auth_user_id", self.client.session
        )

    # AUTH-006: Protected dashboard
    def test_anonymous_dashboard_access(self):
        response = self.client.get(
            self.dashboard_url
        )

        self.assertRedirects(
            response,
            f"{self.login_url}?next={self.dashboard_url}",
            fetch_redirect_response=False
        )
