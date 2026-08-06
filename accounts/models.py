from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


# ---------------------------------------------------------------------------
# Vendor
# ---------------------------------------------------------------------------

class Vendor(models.Model):
    """External vendor/supplier the company pays for goods or services."""

    vendor_name = models.CharField(max_length=200)
    service_provided = models.CharField(
        max_length=150,
        help_text="e.g. PPE Supplier, Logistics, Travel Agent, IT Services.",
    )
    contact_email = models.EmailField(blank=True, null=True)
    contact_phone = models.CharField(max_length=20, blank=True, null=True)
    is_active = models.BooleanField(default=True)

    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["vendor_name"]
        verbose_name = "Vendor"
        verbose_name_plural = "Vendors"

    def __str__(self):
        status = "Active" if self.is_active else "Inactive"
        return f"{self.vendor_name} ({status})"


# ---------------------------------------------------------------------------
# PaymentMode
# ---------------------------------------------------------------------------

class PaymentMode(models.Model):
    """Simple lookup for how a transaction was paid (Bank Transfer, Cash, etc.)."""

    mode_name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["mode_name"]
        verbose_name = "Payment Mode"
        verbose_name_plural = "Payment Modes"

    def __str__(self):
        return self.mode_name


# ---------------------------------------------------------------------------
# Transaction
# ---------------------------------------------------------------------------

class TransactionTypeChoices(models.TextChoices):
    SALARY = "SALARY", "Salary"
    VENDOR_PAYMENT = "VENDOR_PAYMENT", "Vendor Payment"
    OFFICE_EXPENSE = "OFFICE_EXPENSE", "Office Expense"


class TransactionStatusChoices(models.TextChoices):
    PENDING = "PENDING", "Pending"
    COMPLETED = "COMPLETED", "Completed"
    FAILED = "FAILED", "Failed"


class Transaction(models.Model):
    """
    Central financial ledger entry.

    NOTE: `reference_id` is a plain CharField (NOT a ForeignKey) — it stores
    either the `hr.Employee.employee_id` (for Salary transactions) or a
    Vendor's identifying reference (for Vendor Payments), keeping `accounts`
    fully independent of other apps as required.
    """

    transaction_id = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        db_index=True,
        blank=True,
        help_text="Auto-generated unique Transaction ID (e.g. TXN0000001).",
    )

    reference_id = models.CharField(
        max_length=50,
        help_text=(
            "Employee ID (for Salary) or Vendor reference (for Vendor Payment). "
            "Not a DB relation — kept as a string to preserve app independence."
        ),
    )

    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionTypeChoices.choices,
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    mode_of_payment = models.ForeignKey(
        PaymentMode,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions",
    )
    transaction_date = models.DateField(default=timezone.now)
    status = models.CharField(
        max_length=20,
        choices=TransactionStatusChoices.choices,
        default=TransactionStatusChoices.PENDING,
    )

    remarks = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-transaction_date", "-created_at"]
        verbose_name = "Transaction"
        verbose_name_plural = "Transactions"

    def __str__(self):
        return f"{self.transaction_id} - {self.get_transaction_type_display()} - {self.amount}"

    def clean(self):
        if self.amount is not None and self.amount <= 0:
            raise ValidationError({"amount": "Transaction amount must be greater than zero."})

    # -----------------------------------------------------------------
    # AUTO-ID GENERATION LOGIC
    # -----------------------------------------------------------------
    # Format: TXN0000001, TXN0000002, ...
    # A simple globally-incrementing, zero-padded 7-digit sequence prefixed
    # with "TXN". We look at the highest existing transaction_id (string
    # sort works because the numeric part is fixed-width/zero-padded) and
    # add 1. Retries on rare unique-constraint races, same pattern used
    # for Employee.employee_id in the hr app.
    # -----------------------------------------------------------------

    PREFIX = "TXN"

    @classmethod
    def _generate_next_transaction_id(cls):
        last_txn = cls.objects.filter(
            transaction_id__startswith=cls.PREFIX
        ).order_by("-transaction_id").first()

        if last_txn:
            last_seq_str = last_txn.transaction_id[len(cls.PREFIX):]
            try:
                next_seq = int(last_seq_str) + 1
            except ValueError:
                next_seq = 1
        else:
            next_seq = 1

        return f"{cls.PREFIX}{str(next_seq).zfill(7)}"

    def save(self, *args, **kwargs):
        self.full_clean()

        if not self.transaction_id:
            max_retries = 5
            for attempt in range(max_retries):
                self.transaction_id = self._generate_next_transaction_id()
                try:
                    super().save(*args, **kwargs)
                    return
                except Exception:
                    self.transaction_id = ""  # reset & retry
                    if attempt == max_retries - 1:
                        raise
            return
        super().save(*args, **kwargs)