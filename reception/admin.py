from django.contrib import admin
from .models import VisitorLog, CallRecord, PPEItem, PPEAllocation, DocumentCollection


@admin.register(VisitorLog)
class VisitorLogAdmin(admin.ModelAdmin):
    list_display = ("visitor_name", "contact_number", "purpose", "entry_time", "exit_time")
    list_filter = ("entry_time",)
    search_fields = ("visitor_name", "contact_number", "purpose")
    ordering = ("-entry_time",)


@admin.register(CallRecord)
class CallRecordAdmin(admin.ModelAdmin):
    list_display = ("caller_name", "phone_number", "query_details", "date_received")
    list_filter = ("date_received",)
    search_fields = ("caller_name", "phone_number", "query_details")
    ordering = ("-date_received",)


@admin.register(PPEItem)
class PPEItemAdmin(admin.ModelAdmin):
    list_display = ("item_name", "total_stock", "available_stock", "low_stock_threshold", "is_low_stock")
    list_filter = ("item_name",)
    search_fields = ("item_name",)
    ordering = ("item_name",)

    @admin.display(boolean=True, description="Low Stock?")
    def is_low_stock(self, obj):
        return obj.is_low_stock


@admin.register(PPEAllocation)
class PPEAllocationAdmin(admin.ModelAdmin):
    list_display = ("employee_id_reference", "allocated_item", "quantity", "allocation_date")
    list_filter = ("allocated_item", "allocation_date")
    search_fields = ("employee_id_reference", "allocated_item__item_name")
    ordering = ("-allocation_date",)
    autocomplete_fields = ["allocated_item"]


@admin.register(DocumentCollection)
class DocumentCollectionAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id_reference",
        "document_type",
        "collection_date",
        "reported_to_dept",
    )
    list_filter = ("document_type", "reported_to_dept", "collection_date")
    search_fields = ("employee_id_reference",)
    ordering = ("-collection_date",)