from django.contrib import admin
from .models import VesselRequirement, CandidateProfile, CandidateScreening, PrincipalProposal


@admin.register(VesselRequirement)
class VesselRequirementAdmin(admin.ModelAdmin):
    list_display = ("vessel_type", "rank", "open_positions", "status", "principal_name", "created_at")
    list_filter = ("vessel_type", "rank", "status")
    search_fields = ("principal_name", "remarks")
    ordering = ("-created_at",)


@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "rank", "location", "contact_number", "email_id", "availability", "sourced_by", "sourced_date")
    list_filter = ("rank", "availability", "sourced_by")
    search_fields = ("name", "contact_number", "email_id", "passport_details", "cdc_details", "location")
    ordering = ("-sourced_date",)


@admin.register(CandidateScreening)
class CandidateScreeningAdmin(admin.ModelAdmin):
    list_display = ("candidate", "is_cv_good", "reason_for_rejection", "cv_formatted", "cdc_passport_collected", "contract_checked", "screened_by", "screened_at")
    list_filter = ("is_cv_good", "cv_formatted", "cdc_passport_collected", "contract_checked")
    search_fields = ("candidate__name", "reason_for_rejection")


@admin.register(PrincipalProposal)
class PrincipalProposalAdmin(admin.ModelAdmin):
    list_display = ("candidate", "status", "reasons", "documentation_process", "accounts_process", "onboarding_process", "proposed_date")
    list_filter = ("status", "documentation_process", "accounts_process", "onboarding_process")
    search_fields = ("candidate__name", "reasons")
    ordering = ("-updated_at",)