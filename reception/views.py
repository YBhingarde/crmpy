from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin

from crewing.models import (
    VesselRequirement,
    CandidateProfile,
    PrincipalProposal,
    RequirementStatusChoices,
    ProposalStatusChoices,
)


class ReceptionDashboardView(LoginRequiredMixin, TemplateView):
    """
    Central Crewing Dashboard.
    Surfaces:
      - Open vessel requirements (status = NOT_COMPLETED)
      - Candidates currently sitting in the Talent Pool
    """
    template_name = "crewing/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # ---- Open Requirements ----
        open_requirements = VesselRequirement.objects.filter(
            status=RequirementStatusChoices.NOT_COMPLETED
        ).order_by("-created_at")

        # ---- Talent Pool candidates ----
        # A candidate is "in the talent pool" if their linked
        # PrincipalProposal status is TALENT_POOL.
        talent_pool_candidates = CandidateProfile.objects.filter(
            principal_proposal__status=ProposalStatusChoices.TALENT_POOL
        ).order_by("-sourced_date")

        # ---- Supplementary stats ----
        total_open_positions = sum(req.open_positions for req in open_requirements)
        total_candidates = CandidateProfile.objects.count()
        accepted_proposals = PrincipalProposal.objects.filter(
            status=ProposalStatusChoices.ACCEPTED
        ).count()

        context.update({
            "open_requirements": open_requirements,
            "talent_pool_candidates": talent_pool_candidates,
            "total_open_positions": total_open_positions,
            "total_candidates": total_candidates,
            "accepted_proposals": accepted_proposals,
            "open_requirements_count": open_requirements.count(),
            "talent_pool_count": talent_pool_candidates.count(),
        })
        return context