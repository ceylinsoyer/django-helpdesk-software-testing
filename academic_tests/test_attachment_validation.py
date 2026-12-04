
from unittest.mock import patch

from django.test import SimpleTestCase
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile

from helpdesk.validators import validate_file_extension


class AttachmentValidationTests(SimpleTestCase):

    def setUp(self):

        settings_patch = patch.multiple(
            "helpdesk.validators.helpdesk_settings",
            HELPDESK_VALIDATE_ATTACHMENT_TYPES=True,
            HELPDESK_VALID_EXTENSIONS=[".pdf", ".txt"]
        )

        settings_patch.start()
        self.addCleanup(settings_patch.stop)

    # UT-007
    def test_allowed_extension(self):

        file = SimpleUploadedFile(
            "document.pdf", b"Test content"
        )

        self.assertIsNone(
            validate_file_extension(file)
        )

    # UT-008
    def test_uppercase_extension(self):

        file = SimpleUploadedFile(
            "DOCUMENT.PDF", b"Test content"
        )

        self.assertIsNone(
            validate_file_extension(file)
        )

    # UT-009
    def test_unsupported_extension(self):

        file = SimpleUploadedFile(
            "document.xyz", b"Test content"
        )

        with self.assertRaises(ValidationError):
            validate_file_extension(file)

    # UT-010
    def test_file_without_extension(self):

        file = SimpleUploadedFile(
            "document", b"Test content"
        )

        self.assertIsNone(
            validate_file_extension(file)
        )

    # UT-011
    def test_validation_disabled(self):

        file = SimpleUploadedFile(
            "document.xyz", b"Test content"
        )

        with patch(
            "helpdesk.validators.helpdesk_settings."
            "HELPDESK_VALIDATE_ATTACHMENT_TYPES",
            False
        ):

            self.assertIsNone(
                validate_file_extension(file)
            )
