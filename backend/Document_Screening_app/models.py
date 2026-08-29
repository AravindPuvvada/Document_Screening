from django.db import models


class DocumentRecord(models.Model):
    DOCUMENT_TYPES = [
        ('PASSPORT', 'Passport'),
        ('DRIVERS_LICENSE', "Driver's License"),
        ('NATIONAL_ID', 'National ID'),
        ('OTHER', 'Other'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('VERIFIED', 'Verified'),
        ('SUSPICIOUS', 'Suspicious'),
        ('REJECTED', 'Rejected'),
    ]

    document_name = models.CharField(max_length=255)
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES, default='PASSPORT')
    file = models.FileField(upload_to='documents/')
    extracted_text = models.TextField(blank=True, null=True)
    risk_score = models.FloatField(default=0.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    verification_details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.document_name} ({self.status})"


class OCRScan(models.Model):
    """
    Stores an uploaded document and its OCR/MRZ results.
    """

    document = models.FileField(
        upload_to="documents/"
    )

    raw_text = models.JSONField(
        default=list,
        blank=True
    )

    mrz_data = models.JSONField(
        default=dict,
        blank=True
    )

    mrz_valid = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"OCR Scan {self.id}"
