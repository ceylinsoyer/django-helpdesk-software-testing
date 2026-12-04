
from django.test import TestCase
from helpdesk.models import Queue, Ticket


class TicketIntegrationTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.queue = Queue.objects.create(
            title="IT Support",
            slug="academic-it"
        )

    # IT-007: Create a new ticket
    def test_create_ticket(self):
        ticket = Ticket.objects.create(
            title="Computer problem",
            queue=self.queue,
            description="Computer does not start"
        )

        saved_ticket = Ticket.objects.get(pk=ticket.pk)

        self.assertEqual(saved_ticket.title, "Computer problem")
        self.assertEqual(saved_ticket.queue_id, self.queue.pk)

    # IT-008: Default ticket status
    def test_default_status(self):
        ticket = Ticket.objects.create(
            title="Network problem",
            queue=self.queue
        )

        ticket.refresh_from_db()

        self.assertEqual(ticket.status, Ticket.OPEN_STATUS)

    # IT-009: Default priority
    def test_default_priority(self):
        ticket = Ticket.objects.create(
            title="Printer problem",
            queue=self.queue
        )

        ticket.refresh_from_db()

        self.assertEqual(ticket.priority, 3)

    # IT-010: Create an unassigned ticket
    def test_unassigned_ticket(self):
        ticket = Ticket.objects.create(
            title="Software problem",
            queue=self.queue
        )

        ticket.refresh_from_db()

        self.assertIsNone(ticket.assigned_to)

    # IT-011: Maximum title length
    def test_title_exactly_200_characters(self):
        title = "A" * 200

        ticket = Ticket.objects.create(
            title=title,
            queue=self.queue
        )

        ticket.refresh_from_db()

        self.assertEqual(ticket.title, title)
        self.assertEqual(len(ticket.title), 200)

    # IT-012: Title truncation
    def test_title_exceeds_200_characters(self):
        ticket = Ticket.objects.create(
            title="A" * 201,
            queue=self.queue
        )

        ticket.refresh_from_db()

        self.assertEqual(len(ticket.title), 200)
        self.assertEqual(ticket.title, "A" * 197 + "...")
