from django.test import TestCase
from .models import DocumentRecord


class DocumentRecordModelTest(TestCase):
    def test_document_record_creation(self):
        record = DocumentRecord.objects.create(
            document_name="sample_passport.png",
            document_type="PASSPORT",
            risk_score=15.0,
            status="VERIFIED"
        )
        self.assertEqual(record.document_name, "sample_passport.png")
        self.assertEqual(record.status, "VERIFIED")
