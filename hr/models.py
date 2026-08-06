from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone


# ---------------------------------------------------------------------------
# Choice constants
# ---------------------------------------------------------------------------
class RankChoices(models.TextChoices):
    MASTER = "MASTER", "Master"
    CHIEF_OFFICER = "CHIEF_OFFICER", "Chief Officer"
    SECOND_OFFICER = "SECOND_OFFICER", "Second Officer"
    THIRD_OFFICER = "THIRD_OFFICER", "Third Officer"
    CHIEF_ENGINEER = "CHIEF_ENGINEER", "Chief Engineer"
    SECOND_ENGINEER = "SECOND_ENGINEER", "Second Engineer"
    THIRD_ENGINEER = "THIRD_ENGINEER", "Third Engineer"
    FOURTH_ENGINEER = "FOURTH_ENGINEER", "Fourth Engineer"
    BOSUN = "BOSUN", "Bosun"
    AB = "AB", "Able Seaman"
    OS = "OS", "Ordinary Seaman"
    OILER = "OILER", "Oiler"
    COOK = "COOK", "Cook"
    STEWARD = "STEWARD", "Steward"
    CADET = "CADET", "Cadet"


class EmployeeStatusChoices(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    ON_LEAVE = "ON_LEAVE", "On Leave"
    ON_BOARD = "ON_BOARD", "On Board"
    SIGNED_OFF = "SIGNED_OFF", "Signed Off"
    TERMINATED = "TERMINATED", "Terminated"
    RESIGNED = "RESIGNED", "Resigned"


class VesselTypeChoices(models.TextChoices):
    TANKER = "TANKER", "Tanker"
    BULK_CARRIER = "BULK_CARRIER", "Bulk Carrier"
    GENERAL_CARGO = "GENERAL_CARGO", "General Cargo"
    RORO = "RORO", "RORO"
    CONTAINER = "CONTAINER", "Container"
    GAS_CARRIER = "GAS_CARRIER", "Gas Carrier"

class VerificationStatusChoices(models.TextChoices):
    PENDING = "PENDING", "Pending"
    IN_PROGRESS = "IN_PROGRESS", "In Progress"
    VERIFIED = "VERIFIED", "Verified"
    REJECTED = "REJECTED", "Rejected"    
# ---------------------------------------------------------------------------
# Employee
# ---------------------------------------------------------------------------
class Employee(models.Model):
    employee_id = models.CharField(
        max_length=20, unique=True, editable=False, db_index=True, blank=True,
    )
    full_name = models.CharField(max_length=150)

    # --- ADD THESE TWO ---
    rank = models.CharField(
        max_length=30,
        choices=RankChoices.choices,
        blank=True,
        null=True,
    )
    status = models.CharField(
        max_length=20,
        choices=EmployeeStatusChoices.choices,
        default=EmployeeStatusChoices.ACTIVE,
    )
    # ----------------------

    assigned_vessel = models.CharField(
        max_length=20,
        choices=VesselTypeChoices.choices,
        blank=True,
        null=True,
        help_text="Vessel type this employee is currently assigned to.",
    )

    handover_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="handed_over_employees",
    )
    closing_date = models.DateField(null=True, blank=True)

    email = models.EmailField(blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    date_joined = models.DateField(default=timezone.now)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ...keep your existing save()/__str__()/Meta as-is

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Employee"
        verbose_name_plural = "Employees"

    def __str__(self):
        return f"{self.employee_id} - {self.full_name}"

    # -----------------------------------------------------------------
    # AUTO-ID GENERATION LOGIC
    # -----------------------------------------------------------------
    # Format required:  2526OSS0000001
    #   "25"   -> last 2 digits of the fiscal year start (e.g. 2025)
    #   "26"   -> last 2 digits of the fiscal year end   (e.g. 2026)
    #   "OSS"  -> fixed company/brand code (change if needed)
    #   "0000001" -> 7-digit zero-padded sequence number, unique per fiscal-year prefix
    #
    # Fiscal year is assumed to run April -> March (common shipping/India
    # convention). If today's month is >= April, the fiscal year is
    # (this_year, this_year+1); otherwise it's (this_year-1, this_year).
    #
    # The sequence number auto-increments by looking at the last saved
    # Employee whose ID starts with the same fiscal-year prefix ("2526OSS")
    # and taking (last_sequence + 1). This means the sequence naturally
    # resets to 1 at the start of a new fiscal year, while staying globally
    # unique within that year because employee_id itself is unique=True.
    # -----------------------------------------------------------------

    COMPANY_CODE = "OSS"  # <-- change this to your actual company/brand short code

    @staticmethod
    def _get_fiscal_year_prefix(reference_date=None):
        """Returns e.g. '2526' for FY 2025-2026 (April 2025 - March 2026)."""
        reference_date = reference_date or timezone.now().date()
        year = reference_date.year
        if reference_date.month >= 4:
            start_year, end_year = year, year + 1
        else:
            start_year, end_year = year - 1, year
        return f"{str(start_year)[-2:]}{str(end_year)[-2:]}"

    @classmethod
    def _generate_next_employee_id(cls):
        """
        Builds the full prefix (e.g. '2526OSS'), finds the highest existing
        sequence number for that prefix, and returns prefix + next 7-digit
        zero-padded sequence.
        """
        fiscal_prefix = cls._get_fiscal_year_prefix()
        full_prefix = f"{fiscal_prefix}{cls.COMPANY_CODE}"  # e.g. "2526OSS"

        # Find the last employee created under this fiscal-year prefix,
        # ordered by employee_id descending (string sort works here because
        # the numeric part is fixed-width/zero-padded).
        last_employee = (
            cls.objects.filter(employee_id__startswith=full_prefix)
            .order_by("-employee_id")
            .first()
        )

        if last_employee:
            # Extract the trailing 7-digit number and increment it.
            last_seq_str = last_employee.employee_id[len(full_prefix):]
            try:
                next_seq = int(last_seq_str) + 1
            except ValueError:
                next_seq = 1
        else:
            next_seq = 1

        return f"{full_prefix}{str(next_seq).zfill(7)}"

    def save(self, *args, **kwargs):
        # Only auto-generate if employee_id is not already set (so admins
        # can still restore/import records with a pre-existing ID).
        if not self.employee_id:
            # Loop guards against a rare race condition where two saves
            # compute the same "next" ID concurrently; on a unique
            # constraint violation, retry with a fresh sequence number.
            max_retries = 5
            for attempt in range(max_retries):
                candidate_id = self._generate_next_employee_id()
                self.employee_id = candidate_id
                try:
                    super().save(*args, **kwargs)
                    return
                except Exception:
                    self.employee_id = ""  # reset & retry
                    if attempt == max_retries - 1:
                        raise
            return
        super().save(*args, **kwargs)


# ---------------------------------------------------------------------------
# DocumentVerification
# ---------------------------------------------------------------------------

class DocumentVerification(models.Model):
    """
    Tracks the document-readiness pipeline for an Employee before they can
    be marked 'Ready to On Board'.
    """

    employee = models.OneToOneField(
        Employee,
        on_delete=models.CASCADE,
        related_name="document_verification",
    )

    basic_documents_status = models.CharField(
        max_length=20,
        choices=VerificationStatusChoices.choices,
        default=VerificationStatusChoices.PENDING,
        verbose_name="Basic Documents Status",
    )
    vessel_documents_status = models.CharField(
        max_length=20,
        choices=VerificationStatusChoices.choices,
        default=VerificationStatusChoices.PENDING,
        verbose_name="Vessel Documents Status",
    )
    rank_documents_status = models.CharField(
        max_length=20,
        choices=VerificationStatusChoices.choices,
        default=VerificationStatusChoices.PENDING,
        verbose_name="Rank / Certification Status",
    )

    ready_to_onboard = models.BooleanField(
        default=False,
        verbose_name="Ready to On Board",
        help_text="Auto/manual flag confirming all documents are verified.",
    )

    remarks = models.TextField(blank=True, null=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_documents",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Document Verification"
        verbose_name_plural = "Document Verifications"

    def __str__(self):
        return f"Docs for {self.employee.employee_id}"

    def clean(self):
        # Business rule: cannot mark ready_to_onboard True unless all three
        # statuses are VERIFIED.
        if self.ready_to_onboard:
            statuses = [
                self.basic_documents_status,
                self.vessel_documents_status,
                self.rank_documents_status,
            ]
            if any(s != VerificationStatusChoices.VERIFIED for s in statuses):
                raise ValidationError(
                    "Cannot set 'Ready to On Board' until Basic Documents, "
                    "Vessels, and Rank statuses are all VERIFIED."
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


# ---------------------------------------------------------------------------
# JobPosting
# ---------------------------------------------------------------------------

class JobPosting(models.Model):
    """Recruitment / job advertisement tracker."""

    job_id = models.CharField(max_length=20, unique=True, editable=False)
    date_posted = models.DateField(default=timezone.now)
    role = models.CharField(max_length=30, choices=RankChoices.choices)
    description = models.TextField(blank=True, null=True)

    # Advertisement platform toggles
    posted_on_facebook = models.BooleanField(default=False, verbose_name="Facebook")
    posted_on_linkedin = models.BooleanField(default=False, verbose_name="LinkedIn")
    posted_on_instagram = models.BooleanField(default=False, verbose_name="Instagram")
    posted_on_website = models.BooleanField(default=False, verbose_name="Company Website")

    is_active = models.BooleanField(default=True)
    closing_date = models.DateField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_posted"]
        verbose_name = "Job Posting"
        verbose_name_plural = "Job Postings"

    def __str__(self):
        return f"{self.job_id} - {self.get_role_display()}"

    def save(self, *args, **kwargs):
        # Simple sequential Job ID: JOB0001, JOB0002, ...
        if not self.job_id:
            last = JobPosting.objects.order_by("-id").first()
            next_num = (last.id + 1) if last else 1
            self.job_id = f"JOB{str(next_num).zfill(4)}"
        super().save(*args, **kwargs)