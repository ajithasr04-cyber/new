from django.contrib import admin
from .models import ComplaintEvidence, ComplaintReport, SafetyProfile


@admin.register(SafetyProfile)
class SafetyProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "district", "state", "contact_person_1", "contact_person_2", "nearby_police_number")
    search_fields = ("user__username", "district", "state", "contact_person_1", "contact_person_2")


class ComplaintEvidenceInline(admin.TabularInline):
    model = ComplaintEvidence
    extra = 0


@admin.register(ComplaintReport)
class ComplaintReportAdmin(admin.ModelAdmin):
    list_display = ("subject", "user", "category", "urgency", "status", "created_at")
    list_filter = ("category", "urgency", "status", "created_at")
    search_fields = ("subject", "user__username", "location", "details")
    list_editable = ("status",)
    inlines = [ComplaintEvidenceInline]
