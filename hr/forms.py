from django import forms
from .models import Employee, DocumentVerification, JobPosting


# ---------------------------------------------------------------------------
# Shared "Ship's Manifest" styling — navy/brass blueprint theme, distinct
# from the glass-dark theme used in other departments.
# ---------------------------------------------------------------------------

BASE_INPUT = (
    "w-full rounded-lg px-4 py-3 text-amber-50 placeholder-slate-500 outline-none "
    "bg-[#0d1b2a] border border-amber-700/30 focus:border-amber-400/70 "
    "focus:ring-2 focus:ring-amber-400/20 transition-all duration-200 font-mono text-sm"
)
BASE_SELECT = BASE_INPUT + " appearance-none cursor-pointer"
BASE_TEXTAREA = BASE_INPUT + " resize-none"
BASE_DATE = BASE_INPUT


class EmployeeForm(forms.ModelForm):
    """
    Employee intake form. employee_id is intentionally excluded — it is
    auto-stamped by Employee.save() the moment this form is submitted.
    """

    class Meta:
        model = Employee
        fields = [
            "full_name",
            "assigned_vessel",
            "rank",
            "status",
            "handover_to",
            "closing_date",
            "email",
            "phone_number",
            "date_joined",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": BASE_INPUT, "placeholder": "Full legal name"}),
            "assigned_vessel": forms.Select(attrs={"class": BASE_SELECT}),
            "rank": forms.Select(attrs={"class": BASE_SELECT}),
            "status": forms.Select(attrs={"class": BASE_SELECT}),
            "handover_to": forms.Select(attrs={"class": BASE_SELECT}),
            "closing_date": forms.DateInput(attrs={"class": BASE_DATE, "type": "date"}),
            "email": forms.EmailInput(attrs={"class": BASE_INPUT, "placeholder": "name@company.com"}),
            "phone_number": forms.TextInput(attrs={"class": BASE_INPUT, "placeholder": "+91 98765 43210"}),
            "date_joined": forms.DateInput(attrs={"class": BASE_DATE, "type": "date"}),
        }


class DocumentVerificationForm(forms.ModelForm):
    class Meta:
        model = DocumentVerification
        fields = [
            "basic_documents_status",
            "vessel_documents_status",
            "rank_documents_status",
            "ready_to_onboard",
            "remarks",
        ]
        widgets = {
            "basic_documents_status": forms.Select(attrs={"class": BASE_SELECT}),
            "vessel_documents_status": forms.Select(attrs={"class": BASE_SELECT}),
            "rank_documents_status": forms.Select(attrs={"class": BASE_SELECT}),
            "ready_to_onboard": forms.Select(
                choices=((True, "Yes — Cleared for Boarding"), (False, "No — Hold")),
                attrs={"class": BASE_SELECT},
            ),
            "remarks": forms.Textarea(attrs={"class": BASE_TEXTAREA, "rows": 3, "placeholder": "Verification notes..."}),
        }

    def clean(self):
        cleaned_data = super().clean()
        ready = cleaned_data.get("ready_to_onboard")
        statuses = [
            cleaned_data.get("basic_documents_status"),
            cleaned_data.get("vessel_documents_status"),
            cleaned_data.get("rank_documents_status"),
        ]
        if ready and any(s != "VERIFIED" for s in statuses):
            self.add_error(
                "ready_to_onboard",
                "Cannot clear for boarding until Basic Documents, Vessel, and Rank statuses are all VERIFIED.",
            )
        return cleaned_data


class JobPostingForm(forms.ModelForm):
    """
    Job Posting form mirrors the flowchart's 'Advertisement Job Posting'
    branch: Facebook / LinkedIn / Instagram / Website toggles.
    job_id is auto-generated (JOB0001...) — excluded from the form.
    """

    class Meta:
        model = JobPosting
        fields = [
            "date_posted",
            "role",
            "description",
            "posted_on_facebook",
            "posted_on_linkedin",
            "posted_on_instagram",
            "posted_on_website",
            "is_active",
            "closing_date",
        ]
        widgets = {
            "date_posted": forms.DateInput(attrs={"class": BASE_DATE, "type": "date"}),
            "role": forms.Select(attrs={"class": BASE_SELECT}),
            "description": forms.Textarea(attrs={"class": BASE_TEXTAREA, "rows": 4, "placeholder": "Role requirements, experience, contract length..."}),
            "posted_on_facebook": forms.CheckboxInput(attrs={"class": "hr-toggle"}),
            "posted_on_linkedin": forms.CheckboxInput(attrs={"class": "hr-toggle"}),
            "posted_on_instagram": forms.CheckboxInput(attrs={"class": "hr-toggle"}),
            "posted_on_website": forms.CheckboxInput(attrs={"class": "hr-toggle"}),
            "is_active": forms.CheckboxInput(attrs={"class": "hr-toggle"}),
            "closing_date": forms.DateInput(attrs={"class": BASE_DATE, "type": "date"}),
        }