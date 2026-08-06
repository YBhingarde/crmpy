from django.contrib import admin
from .models import Country, VesselOwner, CallReport, Appointment


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(VesselOwner)
class VesselOwnerAdmin(admin.ModelAdmin):
    list_display = (
        "company_name",
        "contact_person",
        "country",
        "email",
        "phone",
        "created_at",
    )
    list_filter = ("country",)
    search_fields = ("company_name", "contact_person", "email", "phone")
    ordering = ("company_name",)
    autocomplete_fields = ["country"]


@admin.register(CallReport)
class CallReportAdmin(admin.ModelAdmin):
    list_display = (
        "vessel_owner",
        "call_date",
        "status",
        "remarks",
    )
    list_filter = ("status", "vessel_owner__country", "call_date")
    search_fields = ("vessel_owner__company_name", "remarks")
    ordering = ("-call_date",)
    autocomplete_fields = ["vessel_owner"]


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "vessel_owner",
        "is_interested",
        "appointment_date",
        "reminder_set",
        "contract_signed",
        "follow_up_date",
    )
    list_filter = (
        "is_interested",
        "contract_signed",
        "reminder_set",
        "vessel_owner__country",
    )
    search_fields = ("vessel_owner__company_name", "reason_for_rejection")
    ordering = ("-created_at",)
    autocomplete_fields = ["vessel_owner"]
    fieldsets = (
        ("Vessel Owner", {"fields": ("vessel_owner", "is_interested")}),
        ("If Interested", {"fields": ("appointment_date", "reminder_set", "contract_signed")}),
        ("If Not Interested", {"fields": ("reason_for_rejection", "follow_up_date")}),
    )