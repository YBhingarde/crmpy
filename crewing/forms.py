from django import forms
from .models import VesselRequirement, CandidateProfile, CandidateScreening, PrincipalProposal


# ---------------------------------------------------------------------------
# Shared Tailwind styling — dark glass theme matching the maritime ERP.
# ---------------------------------------------------------------------------

BASE_INPUT_CLASSES = (
    "w-full rounded-xl px-4 py-3 text-slate-100 placeholder-slate-500 outline-none "
    "bg-white/5 border border-white/10 focus:border-violet-400/60 focus:bg-violet-500/5 "
    "focus:ring-2 focus:ring-violet-400/20 transition-all duration-200"
)
BASE_TEXTAREA_CLASSES = BASE_INPUT_CLASSES + " resize-none"
BASE_SELECT_CLASSES = BASE_INPUT_CLASSES + " appearance-none cursor-pointer"
BASE_CHECKBOX_CLASSES = (
    "w-5 h-5 rounded-md bg-white/5 border border-white/20 text-violet-400 "
    "focus:ring-2 focus:ring-violet-400/30 cursor-pointer"
)
BASE_FILE_CLASSES = (
    "w-full rounded-xl px-4 py-3 text-slate-300 bg-white/5 border border-white/10 "
    "file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-violet-500/20 "
    "file:text-violet-300 file:cursor-pointer cursor-pointer"
)


class VesselRequirementForm(forms.ModelForm):
    class Meta:
        model = VesselRequirement
        fields = ["vessel_type", "rank", "open_positions", "status", "principal_name", "remarks"]
        widgets = {
            "vessel_type": forms.Select(attrs={"class": BASE_SELECT_CLASSES}),
            "rank": forms.Select(attrs={"class": BASE_SELECT_CLASSES}),
            "open_positions": forms.NumberInput(attrs={"class": BASE_INPUT_CLASSES, "min": 1}),
            "status": forms.Select(attrs={"class": BASE_SELECT_CLASSES}),
            "principal_name": forms.TextInput(attrs={"class": BASE_INPUT_CLASSES, "placeholder": "Principal / ship owner name"}),
            "remarks": forms.Textarea(attrs={"class": BASE_TEXTAREA_CLASSES, "rows": 4, "placeholder": "Additional notes..."}),
        }


class CandidateProfileForm(forms.ModelForm):
    class Meta:
        model = CandidateProfile
        fields = [
            "sourced_by", "sourced_date", "rank", "name", "dob", "location",
            "coc", "wk", "previous_vessel_exp",
            "last_wages", "expected_wages",
            "contact_number", "email_id",
            "passport_details", "cdc_details",
            "commercials", "availability", "remarks", "cv_upload",
        ]
        widgets = {
            "sourced_by": forms.TextInput(attrs={"class": BASE_INPUT_CLASSES, "placeholder": "Executive name"}),
            "sourced_date": forms.DateInput(attrs={"class": BASE_INPUT_CLASSES, "type": "date"}),
            "rank": forms.Select(attrs={"class": BASE_SELECT_CLASSES}),
            "name": forms.TextInput(attrs={"class": BASE_INPUT_CLASSES, "placeholder": "Candidate full name"}),
            "dob": forms.DateInput(attrs={"class": BASE_INPUT_CLASSES, "type": "date"}),
            "location": forms.TextInput(attrs={"class": BASE_INPUT_CLASSES, "placeholder": "City, Country"}),
            "coc": forms.TextInput(attrs={"class": BASE_INPUT_CLASSES, "placeholder": "COC number / details"}),
            "wk": forms.TextInput(attrs={"class": BASE_INPUT_CLASSES, "placeholder": "Watchkeeping certificate"}),
            "previous_vessel_exp": forms.Textarea(attrs={"class": BASE_TEXTAREA_CLASSES, "rows": 3, "placeholder": "Vessel types / companies..."}),
            "last_wages": forms.NumberInput(attrs={"class": BASE_INPUT_CLASSES, "step": "0.01", "placeholder": "0.00"}),
            "expected_wages": forms.NumberInput(attrs={"class": BASE_INPUT_CLASSES, "step": "0.01", "placeholder": "0.00"}),
            "contact_number": forms.TextInput(attrs={"class": BASE_INPUT_CLASSES, "placeholder": "+91 98765 43210"}),
            "email_id": forms.EmailInput(attrs={"class": BASE_INPUT_CLASSES, "placeholder": "candidate@email.com"}),
            "passport_details": forms.TextInput(attrs={"class": BASE_INPUT_CLASSES, "placeholder": "Passport number"}),
            "cdc_details": forms.TextInput(attrs={"class": BASE_INPUT_CLASSES, "placeholder": "CDC number"}),
            "commercials": forms.Textarea(attrs={"class": BASE_TEXTAREA_CLASSES, "rows": 3, "placeholder": "Agency fee, contract length..."}),
            "availability": forms.Select(attrs={"class": BASE_SELECT_CLASSES}),
            "remarks": forms.Textarea(attrs={"class": BASE_TEXTAREA_CLASSES, "rows": 3, "placeholder": "Any other notes..."}),
            "cv_upload": forms.ClearableFileInput(attrs={"class": BASE_FILE_CLASSES}),
        }


class CandidateScreeningForm(forms.ModelForm):
    class Meta:
        model = CandidateScreening
        fields = ["is_cv_good", "reason_for_rejection", "cv_formatted", "cdc_passport_collected", "contract_checked"]
        widgets = {
            "is_cv_good": forms.Select(
                choices=((True, "Yes - CV is Good"), (False, "No - CV is Not Good")),
                attrs={"class": BASE_SELECT_CLASSES},
            ),
            "reason_for_rejection": forms.Textarea(attrs={"class": BASE_TEXTAREA_CLASSES, "rows": 3, "placeholder": "Why was the CV rejected?"}),
            "cv_formatted": forms.CheckboxInput(attrs={"class": BASE_CHECKBOX_CLASSES}),
            "cdc_passport_collected": forms.CheckboxInput(attrs={"class": BASE_CHECKBOX_CLASSES}),
            "contract_checked": forms.CheckboxInput(attrs={"class": BASE_CHECKBOX_CLASSES}),
        }

    def clean(self):
        cleaned_data = super().clean()
        is_cv_good = cleaned_data.get("is_cv_good")
        if not is_cv_good and not cleaned_data.get("reason_for_rejection"):
            self.add_error("reason_for_rejection", "Reason for rejection is required when CV is not good.")
        return cleaned_data


class PrincipalProposalForm(forms.ModelForm):
    class Meta:
        model = PrincipalProposal
        fields = ["status", "reasons", "documentation_process", "accounts_process", "onboarding_process"]
        widgets = {
            "status": forms.Select(attrs={"class": BASE_SELECT_CLASSES}),
            "reasons": forms.Textarea(attrs={"class": BASE_TEXTAREA_CLASSES, "rows": 3, "placeholder": "Why did the principal reject this candidate?"}),
            "documentation_process": forms.CheckboxInput(attrs={"class": BASE_CHECKBOX_CLASSES}),
            "accounts_process": forms.CheckboxInput(attrs={"class": BASE_CHECKBOX_CLASSES}),
            "onboarding_process": forms.CheckboxInput(attrs={"class": BASE_CHECKBOX_CLASSES}),
        }

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get("status")
        if status == "REJECTED" and not cleaned_data.get("reasons"):
            self.add_error("reasons", "Reasons are required when the proposal is Rejected.")
        return cleaned_data