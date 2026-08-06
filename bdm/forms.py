from django import forms
from .models import VesselOwner, CallReport, Appointment


# ---------------------------------------------------------------------------
# Shared Tailwind styling for form widgets — dark glass theme matching the
# maritime ERP dashboard aesthetic.
# ---------------------------------------------------------------------------

BASE_INPUT_CLASSES = (
    "w-full rounded-xl px-4 py-3 text-slate-100 placeholder-slate-500 outline-none "
    "bg-white/5 border border-white/10 focus:border-sky-400/60 focus:bg-sky-500/5 "
    "focus:ring-2 focus:ring-sky-400/20 transition-all duration-200"
)

BASE_TEXTAREA_CLASSES = BASE_INPUT_CLASSES + " resize-none"

BASE_SELECT_CLASSES = BASE_INPUT_CLASSES + " appearance-none cursor-pointer"

BASE_CHECKBOX_CLASSES = (
    "w-5 h-5 rounded-md bg-white/5 border border-white/20 text-sky-400 "
    "focus:ring-2 focus:ring-sky-400/30 cursor-pointer"
)


class VesselOwnerForm(forms.ModelForm):
    class Meta:
        model = VesselOwner
        fields = ["company_name", "contact_person", "email", "phone", "country", "notes"]
        widgets = {
            "company_name": forms.TextInput(attrs={
                "class": BASE_INPUT_CLASSES, "placeholder": "e.g. Star Maritime Ltd."
            }),
            "contact_person": forms.TextInput(attrs={
                "class": BASE_INPUT_CLASSES, "placeholder": "Contact person's name"
            }),
            "email": forms.EmailInput(attrs={
                "class": BASE_INPUT_CLASSES, "placeholder": "owner@company.com"
            }),
            "phone": forms.TextInput(attrs={
                "class": BASE_INPUT_CLASSES, "placeholder": "+91 98765 43210"
            }),
            "country": forms.Select(attrs={"class": BASE_SELECT_CLASSES}),
            "notes": forms.Textarea(attrs={
                "class": BASE_TEXTAREA_CLASSES, "rows": 4, "placeholder": "Any additional notes..."
            }),
        }


class CallReportForm(forms.ModelForm):
    class Meta:
        model = CallReport
        fields = ["vessel_owner", "call_date", "status", "remarks"]
        widgets = {
            "vessel_owner": forms.Select(attrs={"class": BASE_SELECT_CLASSES}),
            "call_date": forms.DateInput(attrs={
                "class": BASE_INPUT_CLASSES, "type": "date"
            }),
            "status": forms.Select(attrs={"class": BASE_SELECT_CLASSES}),
            "remarks": forms.Textarea(attrs={
                "class": BASE_TEXTAREA_CLASSES, "rows": 4, "placeholder": "Call summary / notes..."
            }),
        }


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = [
            "vessel_owner",
            "is_interested",
            "appointment_date",
            "reminder_set",
            "contract_signed",
            "reason_for_rejection",
            "follow_up_date",
        ]
        widgets = {
            "vessel_owner": forms.Select(attrs={"class": BASE_SELECT_CLASSES}),
            "is_interested": forms.Select(
                choices=((True, "Yes - Interested"), (False, "No - Not Interested")),
                attrs={"class": BASE_SELECT_CLASSES},
            ),
            "appointment_date": forms.DateTimeInput(attrs={
                "class": BASE_INPUT_CLASSES, "type": "datetime-local"
            }),
            "reminder_set": forms.CheckboxInput(attrs={"class": BASE_CHECKBOX_CLASSES}),
            "contract_signed": forms.CheckboxInput(attrs={"class": BASE_CHECKBOX_CLASSES}),
            "reason_for_rejection": forms.Textarea(attrs={
                "class": BASE_TEXTAREA_CLASSES, "rows": 3, "placeholder": "Why did the owner decline?"
            }),
            "follow_up_date": forms.DateInput(attrs={
                "class": BASE_INPUT_CLASSES, "type": "date"
            }),
        }

    def clean(self):
        """
        Mirror the model's conditional validation at the form level so
        users get an inline error instead of a raw 500/ValidationError
        from model.save() -> full_clean().
        """
        cleaned_data = super().clean()
        is_interested = cleaned_data.get("is_interested")

        if is_interested:
            if not cleaned_data.get("appointment_date"):
                self.add_error("appointment_date", "Appointment date is required when the owner is interested.")
        else:
            if not cleaned_data.get("reason_for_rejection"):
                self.add_error("reason_for_rejection", "Reason for rejection is required when the owner is not interested.")

        return cleaned_data