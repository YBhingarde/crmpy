from django.urls import path
from . import views

app_name = "crewing"

urlpatterns = [
    path("dashboard/", views.CrewingDashboardView.as_view(), name="dashboard"),

    # Vessel Requirement
    path("requirement/add/", views.VesselRequirementCreateView.as_view(), name="requirement-add"),

    # Candidate Profile
    path("candidate/add/", views.CandidateProfileCreateView.as_view(), name="candidate-add"),

    # Candidate Screening (tied to a candidate)
    path("candidate/<int:candidate_pk>/screening/add/", views.CandidateScreeningCreateView.as_view(), name="screening-add"),

    # Principal Proposal (tied to a candidate)
    path("candidate/<int:candidate_pk>/proposal/add/", views.PrincipalProposalCreateView.as_view(), name="proposal-add"),
]