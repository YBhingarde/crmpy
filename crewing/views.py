from django.views.generic import TemplateView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from django.shortcuts import get_object_or_404, redirect

from .models import (
    VesselRequirement,
    CandidateProfile,
    CandidateScreening,
    PrincipalProposal,
    RequirementStatusChoices,
    ProposalStatusChoices,
)
from .forms import (
    VesselRequirementForm,
    CandidateProfileForm,
    CandidateScreeningForm,
    PrincipalProposalForm,
)


class CrewingDashboardView(LoginRequiredMixin, TemplateView):
    """
    Central Crewing Dashboard.
    Surfaces:
      - Open vessel requirements (status = NOT_COMPLETED)
      - Candidates currently sitting in the Talent Pool
    """
    template_name = "crewing/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        open_requirements = VesselRequirement.objects.filter(
            status=RequirementStatusChoices.NOT_COMPLETED
        ).order_by("-created_at")

        talent_pool_candidates = CandidateProfile.objects.filter(
            principal_proposal__status=ProposalStatusChoices.TALENT_POOL
        ).order_by("-sourced_date")

        # All candidates (for screening/proposal quick-access panel)
        all_candidates = CandidateProfile.objects.order_by("-sourced_date")[:15]

        total_open_positions = sum(req.open_positions for req in open_requirements)
        total_candidates = CandidateProfile.objects.count()
        accepted_proposals = PrincipalProposal.objects.filter(
            status=ProposalStatusChoices.ACCEPTED
        ).count()

        context.update({
            "open_requirements": open_requirements,
            "talent_pool_candidates": talent_pool_candidates,
            "all_candidates": all_candidates,
            "total_open_positions": total_open_positions,
            "total_candidates": total_candidates,
            "accepted_proposals": accepted_proposals,
            "open_requirements_count": open_requirements.count(),
            "talent_pool_count": talent_pool_candidates.count(),
        })
        return context


# ---------------------------------------------------------------------------
# VesselRequirement - Create
# ---------------------------------------------------------------------------

class VesselRequirementCreateView(LoginRequiredMixin, CreateView):
    model = VesselRequirement
    form_class = VesselRequirementForm
    template_name = "crewing/requirement_form.html"
    success_url = reverse_lazy("crewing:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f"Requirement added: {self.object.get_rank_display()} for {self.object.get_vessel_type_display()}."
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_title"] = "Add Vessel Requirement"
        context["form_subtitle"] = "Log a new open manning requirement from a principal."
        return context


# ---------------------------------------------------------------------------
# CandidateProfile - Create
# ---------------------------------------------------------------------------

class CandidateProfileCreateView(LoginRequiredMixin, CreateView):
    model = CandidateProfile
    form_class = CandidateProfileForm
    template_name = "crewing/candidate_form.html"
    success_url = reverse_lazy("crewing:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Candidate '{self.object.name}' added successfully.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_title"] = "Add Candidate"
        context["form_subtitle"] = "Source and register a new candidate profile."
        return context


# ---------------------------------------------------------------------------
# CandidateScreening - Create (tied to a specific candidate via URL pk)
# ---------------------------------------------------------------------------

class CandidateScreeningCreateView(LoginRequiredMixin, CreateView):
    model = CandidateScreening
    form_class = CandidateScreeningForm
    template_name = "crewing/screening_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.candidate = get_object_or_404(CandidateProfile, pk=kwargs["candidate_pk"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.candidate = self.candidate
        response = super().form_valid(form)
        messages.success(self.request, f"Screening saved for '{self.candidate.name}'.")
        return response

    def get_success_url(self):
        return reverse("crewing:dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["candidate"] = self.candidate
        context["form_title"] = "Screen Candidate"
        context["form_subtitle"] = f"CV screening checklist for {self.candidate.name}."
        return context


# ---------------------------------------------------------------------------
# PrincipalProposal - Create (tied to a specific candidate via URL pk)
# ---------------------------------------------------------------------------

class PrincipalProposalCreateView(LoginRequiredMixin, CreateView):
    model = PrincipalProposal
    form_class = PrincipalProposalForm
    template_name = "crewing/proposal_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.candidate = get_object_or_404(CandidateProfile, pk=kwargs["candidate_pk"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.candidate = self.candidate
        response = super().form_valid(form)
        messages.success(self.request, f"Proposal outcome recorded for '{self.candidate.name}'.")
        return response

    def get_success_url(self):
        return reverse("crewing:dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["candidate"] = self.candidate
        context["form_title"] = "Principal Proposal"
        context["form_subtitle"] = f"Record principal's decision for {self.candidate.name}."
        return context