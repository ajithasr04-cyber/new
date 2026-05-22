from django.contrib.auth.models import User
from django.db import models


class SafetyProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="safety_profile")
    address = models.TextField()
    district = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default="India")
    pincode = models.CharField(max_length=10)
    contact_person_1 = models.CharField(max_length=15, blank=True)
    contact_person_2 = models.CharField(max_length=15, blank=True)
    nearby_police_number = models.CharField(max_length=15, default="112")

    def __str__(self):
        return f"{self.user.username} safety profile"


class ComplaintReport(models.Model):
    STATUS_PENDING = "Pending"
    STATUS_REVIEWING = "Reviewing"
    STATUS_RESOLVED = "Resolved"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_REVIEWING, "Reviewing"),
        (STATUS_RESOLVED, "Resolved"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="complaint_reports")
    category = models.CharField(max_length=100)
    urgency = models.CharField(max_length=50)
    subject = models.CharField(max_length=200)
    location = models.TextField(blank=True)
    contact = models.CharField(max_length=120, blank=True)
    details = models.TextField()
    evidence_details = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject} - {self.user.username}"


class ComplaintEvidence(models.Model):
    complaint = models.ForeignKey(ComplaintReport, on_delete=models.CASCADE, related_name="files")
    file = models.FileField(upload_to="complaint_evidence/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name
