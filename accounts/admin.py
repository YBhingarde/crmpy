from django.contrib import admin
from .models import Vendor, PaymentMode, Transaction


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = (
        "vendor_name",
        "service_provided",
        "contact_email",
        "contact_phone",
        "is_active",
    )
    list_filter = ("is_active", "service_provided")
    search_fields = ("vendor_name", "service_provided", "contact_email", "contact_phone")
    ordering = ("vendor_name",)


@admin.register(PaymentMode)
class PaymentModeAdmin(admin.ModelAdmin):
    list_display = ("mode_name",)
    search_fields = ("mode_name",)
    ordering = ("mode_name",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "transaction_id",
        "reference_id",
        "transaction_type",
        "amount",
        "mode_of_payment",
        "transaction_date",
        "status",
    )
    list_filter = ("transaction_type", "status", "mode_of_payment", "transaction_date")
    search_fields = ("transaction_id", "reference_id", "remarks")
    readonly_fields = ("transaction_id", "created_at", "updated_at")
    ordering = ("-transaction_date", "-created_at")
    autocomplete_fields = ["mode_of_payment"]
    fieldsets = (
        ("Identification", {"fields": ("transaction_id", "reference_id")}),
        ("Transaction Details", {"fields": ("transaction_type", "amount", "mode_of_payment", "transaction_date", "status")}),
        ("Notes", {"fields": ("remarks",)}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )