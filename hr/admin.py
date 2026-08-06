from django.contrib import admin
from .models import Employee, DocumentVerification, JobPosting


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id",
        "full_name",
        "rank",
        "assigned_vessel",
        "status",
        "handover_to",
        "closing_date",
        "date_joined",
    )
    list_filter = ("rank", "status", "assigned_vessel")
    search_fields = ("employee_id", "full_name", "email", "phone_number")
    readonly_fields = ("employee_id", "created_at", "updated_at")
    ordering = ("-created_at",)
    autocomplete_fields = ["handover_to"]
    fieldsets = (
        ("Identity", {"fields": ("employee_id", "full_name", "email", "phone_number")}),
        ("Assignment", {"fields": ("assigned_vessel", "rank", "status")}),
        ("Handover / Closure", {"fields": ("handover_to", "closing_date")}),
        ("Timestamps", {"fields": ("date_joined", "created_at", "updated_at")}),
    )


@admin.register(DocumentVerification)
class DocumentVerificationAdmin(admin.ModelAdmin):
    list_display = (
        "employee",
        "basic_documents_status",
        "vessel_documents_status",
        "rank_documents_status",
        "ready_to_onboard",
        "verified_by",
        "updated_at",
    )
    list_filter = (
        "basic_documents_status",
        "vessel_documents_status",
        "rank_documents_status",
        "ready_to_onboard",
    )
    search_fields = ("employee__employee_id", "employee__full_name")


@admin.register(JobPosting)
class JobPostingAdmin(admin.ModelAdmin):
    list_display = (
        "job_id",
        "role",
        "date_posted",
        "is_active",
        "posted_on_facebook",
        "posted_on_linkedin",
        "posted_on_instagram",
        "posted_on_website",
    )
    list_filter = ("role", "is_active", "posted_on_facebook", "posted_on_linkedin", "posted_on_instagram", "posted_on_website")
    search_fields = ("job_id", "role", "description")
    readonly_fields = ("job_id",)