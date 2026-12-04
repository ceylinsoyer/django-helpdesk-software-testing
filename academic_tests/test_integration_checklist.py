
from django.test import TestCase
from django.core.exceptions import ValidationError

from helpdesk.models import ChecklistTemplate


class ChecklistIntegrationTests(TestCase):

    # IT-001: Create and save a valid checklist
    def test_create_checklist_template(self):
        template = ChecklistTemplate(
            name="Computer Repair",
            task_list=["Check battery", "Restart computer"]
        )

        template.full_clean()
        template.save()

        self.assertIsNotNone(template.pk)

    # IT-002: Retrieve saved checklist tasks
    def test_retrieve_checklist_tasks(self):
        tasks = ["Check network", "Restart router"]

        template = ChecklistTemplate(
            name="Network Repair",
            task_list=tasks
        )

        template.full_clean()
        template.save()

        saved_template = ChecklistTemplate.objects.get(
            pk=template.pk
        )

        self.assertEqual(saved_template.task_list, tasks)

    # IT-003: Maximum valid name length
    def test_name_exactly_100_characters(self):
        template = ChecklistTemplate(
            name="A" * 100,
            task_list=["Check system"]
        )

        template.full_clean()
        template.save()

        self.assertEqual(len(template.name), 100)

    # IT-004: Name exceeds maximum length
    def test_name_exceeds_100_characters(self):
        template = ChecklistTemplate(
            name="A" * 101,
            task_list=["Check system"]
        )

        with self.assertRaises(ValidationError) as error:
            template.full_clean()

        self.assertIn("name", error.exception.message_dict)

    # IT-005: Empty template name
    def test_empty_template_name(self):
        template = ChecklistTemplate(
            name="",
            task_list=["Check system"]
        )

        with self.assertRaises(ValidationError) as error:
            template.full_clean()

        self.assertIn("name", error.exception.message_dict)

    # IT-006: Invalid task through model validation
    def test_invalid_task_in_template(self):
        template = ChecklistTemplate(
            name="Invalid Checklist",
            task_list=[""]
        )

        with self.assertRaises(ValidationError) as error:
            template.full_clean()

        self.assertIn("task_list", error.exception.message_dict)
