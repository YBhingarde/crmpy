from django.urls import path
from . import views

app_name = "bdm"

urlpatterns = [
    path("dashboard/", views.BDMDashboardView.as_view(), name="dashboard"),

    # Vessel Owner
    path("vessel-owner/add/", views.VesselOwnerCreateView.as_view(), name="vessel-owner-add"),
    path("vessel-owner/<int:pk>/edit/", views.VesselOwnerUpdateView.as_view(), name="vessel-owner-edit"),

    # Daily Call Report
    path("call-report/add/", views.CallReportCreateView.as_view(), name="call-report-add"),

    # Appointment
    path("appointment/add/", views.AppointmentCreateView.as_view(), name="appointment-add"),
]