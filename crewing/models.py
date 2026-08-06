from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError


# ---------------------------------------------------------------------------
# Shared Choice Constants
# ---------------------------------------------------------------------------

class VesselTypeChoices(models.TextChoices):
    TANKER = "TANKER", "Tanker"
    BULK_CARRIER = "BULK_CARRIER", "Bulk Carrier"
    GENERAL_CARGO = "GENERAL_CARGO", "General Cargo"
    RORO = "RORO", "RORO"
    CONTAINER = "CONTAINER", "Container"
    GAS_CARRIER = "GAS_CARRIER", "Gas Carrier"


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


class RequirementStatusChoices(models.TextChoices):
    COMPLETED = "COMPLETED", "Completed"
    NOT_COMPLETED = "NOT_COMPLETED", "Not Completed"


class AvailabilityChoices(models.TextChoices):
    IMMEDIATE = "IMMEDIATE", "Immediate"
    WITHIN_15_DAYS = "WITHIN_15_DAYS", "Within 15 Days"
    WITHIN_30_DAYS = "WITHIN_30_DAYS", "Within 30 Days"
    NOT_AVAILABLE = "NOT_AVAILABLE", "Not Available"


class ProposalStatusChoices(models.TextChoices):
    ACCEPTED = "ACCEPTED", "Accepted"
    REJECTED = "REJECTED", "Rejected"
    TALENT_POOL = "TALENT_POOL", "Talent Pool"


# ---------------------------------------------------------------------------
# VesselRequirement
# ---------------------------------------------------------------------------

class VesselRequirement(models.Model):
    vessel_type = models.CharField(max_length=20, choices=VesselTypeChoices.choices)
    rank = models.CharField(max_length=30, choices=RankChoices.choices)
    open_positions = models.PositiveIntegerField(default=1)
    status = models.CharField(
        max_length=20,
        choices=RequirementStatusChoices.choices,
        default=RequirementStatusChoices.NOT_COMPLETED,
    )
    principal_name = models.CharField(max_length=150, blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Vessel Requirement"
        verbose_name_plural = "Vessel Requirements"

    def __str__(self):
        return f"{self.get_vessel_type_display()} - {self.get_rank_display()} ({self.open_positions} open)"

    @property
    def is_open(self):
        return self.status == RequirementStatusChoices.NOT_COMPLETED


# ---------------------------------------------------------------------------
# CandidateProfile
# ---------------------------------------------------------------------------

def cv_upload_path(instance, filename):
    safe_name = "".join(c for c in instance.name if c.isalnum() or c in (" ", "_")).strip()
    return f"crewing/cvs/{safe_name or 'unnamed'}/{filename}"


class CandidateProfile(models.Model):
    sourced_by = models.CharField(max_length=100)
    sourced_date = models.DateField()
    rank = models.CharField(max_length=30, choices=RankChoices.choices)
    name = models.CharField(max_length=150)
    dob = models.DateField(verbose_name="Date of Birth")
    location = models.CharField(max_length=150)
    coc = models.CharField(max_length=100, verbose_name="COC (Certificate of Competency)", blank=True, null=True)
    wk = models.CharField(max_length=100, verbose_name="Watchkeeping (WK) Certificate", blank=True, null=True)
    previous_vessel_exp = models.TextField(verbose_name="Previous Vessel Experience", blank=True, null=True)
    last_wages = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    expected_wages = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    contact_number = models.CharField(max_length=20)
    email_id = models.EmailField(blank=True, null=True)
    passport_details = models.CharField(max_length=100, blank=True, null=True)
    cdc_details = models.CharField(max_length=100, verbose_name="CDC Details", blank=True, null=True)
    commercials = models.TextField(blank=True, null=True)
    availability = models.CharField(
        max_length=20, choices=AvailabilityChoices.choices, default=AvailabilityChoices.NOT_AVAILABLE
    )
    remarks = models.TextField(blank=True, null=True)
    cv_upload = models.FileField(upload_to=cv_upload_path, blank=True, null=True, verbose_name="CV Upload")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-sourced_date"]
        verbose_name = "Candidate Profile"
        verbose_name_plural = "Candidate Profiles"

    def __str__(self):
        return f"{self.name} - {self.get_rank_display()}"


# ---------------------------------------------------------------------------
# CandidateScreening
# ---------------------------------------------------------------------------

class CandidateScreening(models.Model):
    candidate = models.OneToOneField(CandidateProfile, on_delete=models.CASCADE, related_name="screening")
    is_cv_good = models.BooleanField(default=False, verbose_name="Is CV Good?")
    reason_for_rejection = models.TextField(blank=True, null=True)
    cv_formatted = models.BooleanField(default=False, verbose_name="CV Formatted")
    cdc_passport_collected = models.BooleanField(default=False, verbose_name="CDC & Passport Collected")
    contract_checked = models.BooleanField(default=False, verbose_name="Contract Checked")
    screened_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="screened_candidates",
    )
    screened_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Candidate Screening"
        verbose_name_plural = "Candidate Screenings"

    def __str__(self):
        return f"Screening for {self.candidate.name}"

    def clean(self):
        if not self.is_cv_good and not self.reason_for_rejection:
            raise ValidationError({"reason_for_rejection": "Reason for rejection is required when CV is not good."})
        if self.is_cv_good:
            self.reason_for_rejection = None

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


# ---------------------------------------------------------------------------
# PrincipalProposal
# ---------------------------------------------------------------------------

class PrincipalProposal(models.Model):
    candidate = models.OneToOneField(CandidateProfile, on_delete=models.CASCADE, related_name="principal_proposal")
    status = models.CharField(max_length=20, choices=ProposalStatusChoices.choices, default=ProposalStatusChoices.TALENT_POOL)
    reasons = models.TextField(blank=True, null=True)
    documentation_process = models.BooleanField(default=False)
    accounts_process = models.BooleanField(default=False)
    onboarding_process = models.BooleanField(default=False)
    proposed_date = models.DateField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "Principal Proposal"
        verbose_name_plural = "Principal Proposals"

    def __str__(self):
        return f"{self.candidate.name} - {self.get_status_display()}"

    def clean(self):
        if self.status == ProposalStatusChoices.REJECTED and not self.reasons:
            raise ValidationError({"reasons": "Reasons are required when a proposal is Rejected."})
        if self.status != ProposalStatusChoices.REJECTED:
            self.reasons = None
        if self.status != ProposalStatusChoices.ACCEPTED:
            self.documentation_process = False
            self.accounts_process = False
            self.onboarding_process = False

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_fully_onboarded(self):
        return (
            self.status == ProposalStatusChoices.ACCEPTED
            and self.documentation_process
            and self.accounts_process
            and self.onboarding_process
        )