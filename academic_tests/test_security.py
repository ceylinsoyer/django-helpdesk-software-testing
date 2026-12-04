
from django.test import TestCase, Client, override_settings
from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework.test import APITestCase

from helpdesk.models import Queue, Ticket


User = get_user_model()


class TicketSecurityTests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.staff = User.objects.create_user(
            username="security_staff",
            password="LocalSecurityTest2026!",
            is_staff=True
        )

        cls.customer = User.objects.create_user(
            username="security_customer",
            password="LocalSecurityTest2026!",
            is_staff=False
        )

        cls.queue = Queue.objects.create(
            title="Security Test Queue",
            slug="security-test"
        )

        cls.ticket = Ticket.objects.create(
            queue=cls.queue,
            title="Protected Security Ticket",
            description="Security testing data.",
            priority=3
        )

        cls.ticket_url = f"/api/tickets/{cls.ticket.pk}/"

    # SEC-001: Authorized staff access
    def test_staff_can_read_ticket(self):

        self.client.force_authenticate(user=self.staff)

        response = self.client.get(self.ticket_url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["title"],
            self.ticket.title
        )

    # SEC-002: Anonymous read access
    def test_anonymous_cannot_read_ticket(self):

        response = self.client.get(self.ticket_url)

        self.assertIn(response.status_code, (401, 403))

    # SEC-003: Anonymous modification
    def test_anonymous_cannot_modify_ticket(self):

        original_title = self.ticket.title

        response = self.client.patch(
            self.ticket_url,
            {"title": "Unauthorized modification"},
            format="json"
        )

        self.assertIn(response.status_code, (401, 403))

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.title,
            original_title
        )

    # SEC-004: Non-staff read access
    def test_non_staff_cannot_read_ticket(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(self.ticket_url)

        self.assertIn(response.status_code, (401, 403))

    # SEC-005: Non-staff modification
    def test_non_staff_cannot_modify_ticket(self):

        self.client.force_authenticate(
            user=self.customer
        )

        original_title = self.ticket.title

        response = self.client.patch(
            self.ticket_url,
            {"title": "Non-staff modification"},
            format="json"
        )

        self.assertIn(response.status_code, (401, 403))

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.title,
            original_title
        )


@override_settings(
    LOGIN_URL="helpdesk:login",
    SITE_ID=1
)
class CSRFProtectionTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.password = "LocalCSRFTest2026!"

        cls.user = User.objects.create_user(
            username="csrf_test_user",
            password=cls.password,
            is_staff=True
        )

    def setUp(self):

        self.secure_client = Client(
            enforce_csrf_checks=True
        )

        self.login_url = reverse("helpdesk:login")
        self.logout_url = reverse("helpdesk:logout")

    # SEC-006: Login without CSRF token
    def test_login_without_csrf_token(self):

        response = self.secure_client.post(
            self.login_url,
            {
                "username": self.user.username,
                "password": self.password
            }
        )

        self.assertEqual(response.status_code, 403)

        self.assertNotIn(
            "_auth_user_id",
            self.secure_client.session
        )

    # SEC-007: Logout without CSRF token
    def test_logout_without_csrf_token(self):

        self.secure_client.force_login(self.user)

        self.assertIn(
            "_auth_user_id",
            self.secure_client.session
        )

        response = self.secure_client.post(
            self.logout_url
        )

        self.assertEqual(response.status_code, 403)

        self.assertEqual(
            self.secure_client.session.get("_auth_user_id"),
            str(self.user.pk)
        )
