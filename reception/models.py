from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


# ---------------------------------------------------------------------------
# VisitorLog
# ---------------------------------------------------------------------------

class VisitorLog(models.Model):
    """Front-desk visitor entry/exit register."""

    visitor_name = models.CharField(max_length=150)
    contact_number = models.CharField(max_length=20, blank=True, null=True)
    purpose = models.CharField(max_length=255, help_text="Reason for the visit.")
    entry_time = models.DateTimeField(default=timezone.now)
    exit_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-entry_time"]
        verbose_name = "Visitor Log"
        verbose_name_plural = "Visitor Logs"

    def __str__(self):
        return f"{self.visitor_name} - {self.entry_time.strftime('%Y-%m-%d %H:%M')}"

    def clean(self):
        if self.exit_time and self.entry_time and self.exit_time < self.entry_time:
            raise ValidationError({"exit_time": "Exit time cannot be before entry time."})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_currently_in(self):
        """True if the visitor hasn't logged an exit yet."""
        return self.exit_time is None


# ---------------------------------------------------------------------------
# CallRecord
# ---------------------------------------------------------------------------

class CallRecord(models.Model):
    """Front-desk incoming call register."""

    caller_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=20)
    query_details = models.TextField(blank=True, null=True)
    date_received = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-date_received"]
        verbose_name = "Call Record"
        verbose_name_plural = "Call Records"

    def __str__(self):
        return f"{self.caller_name} - {self.date_received.strftime('%Y-%m-%d %H:%M')}"


# ---------------------------------------------------------------------------
# PPEItem
# ---------------------------------------------------------------------------

class PPEItem(models.Model):
    """
    Master inventory record for a PPE (Personal Protective Equipment) item
    — e.g. Boiler Suit, Helmet, Safety Shoes.
    """

    item_name = models.CharField(max_length=100, unique=True)
    total_stock = models.PositiveIntegerField(default=0)
    available_stock = models.PositiveIntegerField(default=0)

    # Threshold below which the item is flagged as "low stock" on the dashboard.
    low_stock_threshold = models.PositiveIntegerField(
        default=5,
        help_text="Dashboard flags this item as low-stock when available_stock falls at/below this number.",
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["item_name"]
        verbose_name = "PPE Item"
        verbose_name_plural = "PPE Items"

    def __str__(self):
        return f"{self.item_name} ({self.available_stock}/{self.total_stock})"

    def clean(self):
        if self.available_stock > self.total_stock:
            raise ValidationError(
                {"available_stock": "Available stock cannot exceed total stock."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_low_stock(self):
        return self.available_stock <= self.low_stock_threshold


# ---------------------------------------------------------------------------
# PPEAllocation
# ---------------------------------------------------------------------------

class PPEAllocation(models.Model):
    """
    Records a PPE item being issued to an employee.

    NOTE: `employee_id_reference` is a plain CharField (NOT a ForeignKey) so
    that the `reception` app remains fully independent of the `hr` app, per
    business requirement. It should store the hr.Employee.employee_id string
    (e.g. '2526OSS0000001') for manual cross-referencing.
    """

    employee_id_reference = models.CharField(
        max_length=20,
        help_text="Employee ID string from the HR app (e.g. 2526OSS0000001). Not a DB relation.",
    )
    allocated_item = models.ForeignKey(
        PPEItem,
        on_delete=models.CASCADE,
        related_name="allocations",
    )
    quantity = models.PositiveIntegerField(default=1)
    allocation_date = models.DateField(default=timezone.now)

    remarks = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-allocation_date"]
        verbose_name = "PPE Allocation"
        verbose_name_plural = "PPE Allocations"

    def __str__(self):
        return f"{self.employee_id_reference} - {self.allocated_item.item_name} x{self.quantity}"

    def clean(self):
        # Prevent allocating more than what's currently available in stock.
        if self.allocated_item_id:
            item = self.allocated_item
            # When editing an existing allocation, add back its original
            # quantity before checking, so re-saving the same record doesn't
            # falsely trigger an insufficient-stock error.
            already_deducted = 0
            if self.pk:
                original = PPEAllocation.objects.filter(pk=self.pk).first()
                if original:
                    already_deducted = original.quantity

            effective_available = item.available_stock + already_deducted
            if self.quantity > effective_available:
                raise ValidationError(
                    {"quantity": f"Only {effective_available} unit(s) of '{item.item_name}' available."}
                )

    def save(self, *args, **kwargs):
        self.full_clean()

        is_new = self._state.adding
        previous_quantity = 0
        if not is_new:
            previous = PPEAllocation.objects.filter(pk=self.pk).first()
            previous_quantity = previous.quantity if previous else 0

        super().save(*args, **kwargs)

        # ------------------------------------------------------------
        # Auto-adjust PPEItem.available_stock whenever an allocation is
        # created or its quantity is changed.
        # ------------------------------------------------------------
        item = self.allocated_item
        if is_new:
            item.available_stock = max(item.available_stock - self.quantity, 0)
        else:
            delta = self.quantity - previous_quantity
            item.available_stock = max(item.available_stock - delta, 0)
        item.save(update_fields=["available_stock"])

    def delete(self, *args, **kwargs):
        # Restock the item when an allocation record is deleted.
        item = self.allocated_item
        item.available_stock = min(item.available_stock + self.quantity, item.total_stock)
        item.save(update_fields=["available_stock"])
        super().delete(*args, **kwargs)


# ---------------------------------------------------------------------------
# DocumentCollection
# ---------------------------------------------------------------------------

class DocumentTypeChoices(models.TextChoices):
    CDC = "CDC", "CDC"
    PASSPORT = "PASSPORT", "Passport"
    BASIC_DOCS = "BASIC_DOCS", "Basic Docs"


class DocumentCollection(models.Model):
    """
    Logs physical documents collected at reception from an employee, before
    they're routed to the relevant department (e.g. HR document verification).

    NOTE: `employee_id_reference` is a plain CharField (NOT a ForeignKey),
    keeping `reception` independent of `hr`.
    """

    employee_id_reference = models.CharField(
        max_length=20,
        help_text="Employee ID string from the HR app (e.g. 2526OSS0000001). Not a DB relation.",
    )
    document_type = models.CharField(max_length=20, choices=DocumentTypeChoices.choices)
    collection_date = models.DateField(default=timezone.now)
    reported_to_dept = models.BooleanField(
        default=False,
        verbose_name="Reported to Department",
        help_text="Whether this collected document has been reported/handed over to the concerned department.",
    )

    remarks = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-collection_date"]
        verbose_name = "Document Collection"
        verbose_name_plural = "Document Collections"

    def __str__(self):
        return f"{self.employee_id_reference} - {self.get_document_type_display()}"