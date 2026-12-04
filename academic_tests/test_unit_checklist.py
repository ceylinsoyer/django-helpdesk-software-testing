
from django.test import SimpleTestCase
from django.core.exceptions import ValidationError

from helpdesk.models import is_a_list_without_empty_element


class ChecklistUnitTests(SimpleTestCase):

    # UT-001: Valid task list
    def test_valid_task_list(self):
        tasks = ["Check battery", "Restart computer"]
        result = is_a_list_without_empty_element(tasks)
        self.assertIsNone(result)

    # UT-002: Invalid data type
    def test_non_list_input(self):
        with self.assertRaises(ValidationError):
            is_a_list_without_empty_element("Restart")

    # UT-003: Numeric task
    def test_numeric_task(self):
        with self.assertRaises(ValidationError):
            is_a_list_without_empty_element([123])

    # UT-004: Empty string
    def test_empty_task(self):
        with self.assertRaises(ValidationError):
            is_a_list_without_empty_element([""])

    # UT-005: Whitespace-only string
    def test_whitespace_task(self):
        with self.assertRaises(ValidationError):
            is_a_list_without_empty_element(["   "])

    # UT-006: Mixed valid and invalid tasks
    def test_mixed_task_list(self):
        with self.assertRaises(ValidationError):
            is_a_list_without_empty_element(
                ["Restart computer", ""]
            )
