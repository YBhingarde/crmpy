from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


# ---------------------------------------------------------------------------
# Country
# ---------------------------------------------------------------------------

class Country(models.Model):
    """
    Simple lookup model for countries the BDM team operates in
    (e.g. Dubai, Turkey, Greece, Hongkong, Canada).

    NOTE: Kept as a plain model (not Django's built-in) so BDM can manage
    its own country list independently of any other app.
    """
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Country"
        verbose_name_plural = "Countries"

    def __str__(self):
        return self.name


# ---------------------------------------------------------------------------
# VesselOwner
# ---------------------------------------------------------------------------

class VesselOwner(models.Model):
    """A vessel-owning company / principal that BDM engages with."""

    company_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=150, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)

    country = models.ForeignKey(
        Country,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="vessel_owners",
    )

    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["company_name"]
        verbose_name = "Vessel Owner"
        verbose_name_plural = "Vessel Owners"

    def __str__(self):
        return f"{self.company_name} ({self.country})"


# ---------------------------------------------------------------------------
# CallReport
# ---------------------------------------------------------------------------

class CallStatusChoices(models.TextChoices):
    RED = "RED", "Red / No Answer"
    YELLOW = "YELLOW", "Yellow / Follow-up"
    GREEN = "GREEN", "Green / Positive"


class CallReport(models.Model):
    """Daily calling-activity log against a VesselOwner."""

    vessel_owner = models.ForeignKey(
        VesselOwner,
        on_delete=models.CASCADE,
        related_name="call_reports",
    )
    call_date = models.DateField(default=timezone.now)
    status = models.CharField(
        max_length=10,
        choices=CallStatusChoices.choices,
        default=CallStatusChoices.YELLOW,
    )
    remarks = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-call_date"]
        verbose_name = "Call Report"
        verbose_name_plural = "Call Reports"

    def __str__(self):
        return f"{self.vessel_owner.company_name} - {self.call_date} - {self.get_status_display()}"


# ---------------------------------------------------------------------------
# Appointment
# ---------------------------------------------------------------------------

class Appointment(models.Model):
    """
    Tracks a business-development appointment/meeting outcome with a
    VesselOwner.

    Business rule:
      - is_interested = True  -> appointment_date, reminder_set, contract_signed apply
      - is_interested = False -> reason_for_rejection, follow_up_date apply
    """

    vessel_owner = models.ForeignKey(
        VesselOwner,
        on_delete=models.CASCADE,
        related_name="appointments",
    )

    is_interested = models.BooleanField(
        default=True,
        verbose_name="Is Interested?",
        help_text="Yes = owner interested (schedule appointment), No = owner declined.",
    )

    # --------- Populated only when is_interested = True ---------
    appointment_date = models.DateTimeField(blank=True, null=True)
    reminder_set = models.BooleanField(default=False)
    contract_signed = models.BooleanField(default=False)

    # --------- Populated only when is_interested = False ---------
    reason_for_rejection = models.TextField(blank=True, null=True)
    follow_up_date = models.DateField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Appointment"
        verbose_name_plural = "Appointments"

    def __str__(self):
        outcome = "Interested" if self.is_interested else "Not Interested"
        return f"{self.vessel_owner.company_name} - {outcome}"

    def clean(self):
        # Enforce conditional-field business logic + auto-clear stale data.
        if self.is_interested:
            if not self.appointment_date:
                raise ValidationError(
                    {"appointment_date": "Appointment date is required when the owner is interested."}
                )
            # Clear "not interested" branch fields
            self.reason_for_rejection = None
            self.follow_up_date = None
        else:
            if not self.reason_for_rejection:
                raise ValidationError(
                    {"reason_for_rejection": "Reason for rejection is required when the owner is not interested."}
                )
            # Clear "interested" branch fields
            self.appointment_date = None
            self.reminder_set = False
            self.contract_signed = False

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_upcoming(self):
        return bool(
            self.is_interested
            and self.appointment_date
            and self.appointment_date >= timezone.now()
        )