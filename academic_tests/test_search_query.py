
from django.test import TestCase

from helpdesk.models import Queue, Ticket
from helpdesk.query import get_search_filter_args


class SearchQueryTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.it_queue = Queue.objects.create(
            title="IT Support",
            slug="query-it"
        )

        cls.hr_queue = Queue.objects.create(
            title="Human Resources",
            slug="query-hr"
        )

        cls.network_ticket = Ticket.objects.create(
            queue=cls.it_queue,
            title="Network failure",
            description="Connection timeout detected.",
            priority=1
        )

        cls.printer_ticket = Ticket.objects.create(
            queue=cls.it_queue,
            title="Printer failure",
            description="Paper jam detected.",
            priority=3
        )

        cls.hr_ticket = Ticket.objects.create(
            queue=cls.hr_queue,
            title="Leave request",
            description="Annual leave application.",
            priority=5
        )

    def search(self, search_text):

        query = get_search_filter_args(search_text)

        return set(
            Ticket.objects.filter(query)
            .values_list("pk", flat=True)
        )

    # IT-013
    def test_search_by_queue(self):

        result = self.search("queue:IT Support")

        self.assertEqual(
            result,
            {
                self.network_ticket.pk,
                self.printer_ticket.pk
            }
        )

    # IT-014
    def test_search_by_priority(self):

        result = self.search("priority:1")

        self.assertEqual(
            result,
            {self.network_ticket.pk}
        )

    # IT-015
    def test_search_with_or_operator(self):

        result = self.search("Network OR Printer")

        self.assertEqual(
            result,
            {
                self.network_ticket.pk,
                self.printer_ticket.pk
            }
        )

    # IT-016
    def test_case_insensitive_search(self):

        result = self.search("NETWORK")

        self.assertEqual(
            result,
            {self.network_ticket.pk}
        )

    # IT-017
    def test_search_by_description(self):

        result = self.search("Connection timeout")

        self.assertEqual(
            result,
            {self.network_ticket.pk}
        )

    # IT-018
    def test_search_without_matches(self):

        result = self.search(
            "nonexistent-keyword-xyz"
        )

        self.assertEqual(result, set())

    # IT-019
    def test_empty_search(self):

        result = self.search("")

        self.assertEqual(
            result,
            {
                self.network_ticket.pk,
                self.printer_ticket.pk,
                self.hr_ticket.pk
            }
        )
