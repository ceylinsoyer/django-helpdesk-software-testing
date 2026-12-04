
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from helpdesk.models import Queue, Ticket


User = get_user_model()


class TicketAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        cls.queue = Queue.objects.create(
            title="IT Support",
            slug="academic-api"
        )

        cls.staff_user = User.objects.create_user(
            username="test_staff",
            is_staff=True
        )

        cls.normal_user = User.objects.create_user(
            username="test_customer",
            is_staff=False
        )

        cls.agent = User.objects.create_user(
            username="test_agent",
            is_staff=True
        )

    def setUp(self):
        self.client.force_authenticate(
            user=self.staff_user
        )

        self.url = "/api/tickets/"

        self.payload = {
            "queue": self.queue.pk,
            "title": "Academic API Test",
            "description": "Ticket created during testing",
            "priority": 3
        }

    # API-001: Minimum valid priority
    def test_priority_minimum(self):
        self.payload["priority"] = 1

        response = self.client.post(
            self.url, self.payload, format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        ticket = Ticket.objects.get(
            pk=response.data["id"]
        )

        self.assertEqual(ticket.priority, 1)

    # API-002: Maximum valid priority
    def test_priority_maximum(self):
        self.payload["priority"] = 5

        response = self.client.post(
            self.url, self.payload, format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        ticket = Ticket.objects.get(
            pk=response.data["id"]
        )

        self.assertEqual(ticket.priority, 5)

    # API-003: Priority below valid range
    def test_priority_below_minimum(self):
        self.payload["priority"] = 0

        response = self.client.post(
            self.url, self.payload, format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("priority", response.data)
        self.assertFalse(Ticket.objects.exists())

    # API-004: Priority above valid range
    def test_priority_above_maximum(self):
        self.payload["priority"] = 6

        response = self.client.post(
            self.url, self.payload, format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("priority", response.data)
        self.assertFalse(Ticket.objects.exists())

    # API-005: Missing required title
    def test_missing_title(self):
        del self.payload["title"]

        response = self.client.post(
            self.url, self.payload, format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("title", response.data)
        self.assertFalse(Ticket.objects.exists())

    # API-006: Anonymous access
    def test_anonymous_ticket_creation(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            self.url, self.payload, format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertFalse(Ticket.objects.exists())

    # API-007: Non-staff access
    def test_non_staff_ticket_creation(self):
        self.client.force_authenticate(
            user=self.normal_user
        )

        response = self.client.post(
            self.url, self.payload, format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertFalse(Ticket.objects.exists())

    # API-008: Assign ticket using PATCH
    def test_assign_ticket(self):
        ticket = Ticket.objects.create(
            queue=self.queue,
            title="Assignment Test",
            priority=3
        )

        response = self.client.patch(
            f"{self.url}{ticket.pk}/",
            {"assigned_to": self.agent.pk},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        ticket.refresh_from_db()

        self.assertEqual(
            ticket.assigned_to_id,
            self.agent.pk
        )

        self.assertEqual(
            ticket.title, "Assignment Test"
        )

        self.assertEqual(ticket.priority, 3)
