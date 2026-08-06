from itertools import groupby
from django.views.generic import TemplateView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.utils import timezone

from .models import Country, VesselOwner, CallReport, Appointment, CallStatusChoices
from .forms import VesselOwnerForm,CallReportForm, AppointmentForm


class BDMDashboardView(LoginRequiredMixin, TemplateView):
    """
    Central Business Development Dashboard.
    Surfaces:
      - Vessel owners grouped country-wise
      - Daily call reports (Red / Yellow / Green breakdown)
      - Upcoming appointments and pending follow-ups
    """
    template_name = "bdm/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()
        today = now.date()

        countries = Country.objects.prefetch_related("vessel_owners").order_by("name")
        countries_with_owners = [
            {"country": country, "owners": country.vessel_owners.all(), "count": country.vessel_owners.count()}
            for country in countries
        ]

        todays_calls = CallReport.objects.filter(call_date=today).select_related("vessel_owner")
        call_report_summary = {
            "red": todays_calls.filter(status=CallStatusChoices.RED),
            "yellow": todays_calls.filter(status=CallStatusChoices.YELLOW),
            "green": todays_calls.filter(status=CallStatusChoices.GREEN),
        }

        upcoming_appointments = (
            Appointment.objects.filter(is_interested=True, appointment_date__gte=now)
            .select_related("vessel_owner")
            .order_by("appointment_date")
        )

        pending_followups = (
            Appointment.objects.filter(is_interested=False, follow_up_date__gte=today)
            .select_related("vessel_owner")
            .order_by("follow_up_date")
        )

        total_owners = VesselOwner.objects.count()
        total_contracts_signed = Appointment.objects.filter(contract_signed=True).count()

        context.update({
            "countries_with_owners": countries_with_owners,
            "call_report_summary": call_report_summary,
            "red_count": call_report_summary["red"].count(),
            "yellow_count": call_report_summary["yellow"].count(),
            "green_count": call_report_summary["green"].count(),
            "upcoming_appointments": upcoming_appointments,
            "pending_followups": pending_followups,
            "total_owners": total_owners,
            "total_contracts_signed": total_contracts_signed,
        })
        return context


# ---------------------------------------------------------------------------
# VesselOwner - Create / Update
# ---------------------------------------------------------------------------

class VesselOwnerCreateView(LoginRequiredMixin, CreateView):
    model = VesselOwner
    form_class = VesselOwnerForm
    template_name = "bdm/vessel_owner_form.html"
    success_url = reverse_lazy("bdm:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Vessel owner '{self.object.company_name}' added successfully.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_title"] = "Add Vessel Owner"
        context["form_subtitle"] = "Register a new vessel-owning company / principal."
        return context


class VesselOwnerUpdateView(LoginRequiredMixin, UpdateView):
    model = VesselOwner
    form_class = VesselOwnerForm
    template_name = "bdm/vessel_owner_form.html"
    success_url = reverse_lazy("bdm:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Vessel owner '{self.object.company_name}' updated successfully.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_title"] = "Edit Vessel Owner"
        context["form_subtitle"] = f"Update details for {self.object.company_name}."
        return context


# ---------------------------------------------------------------------------
# DailyCallReport - Create
# ---------------------------------------------------------------------------

class CallReportCreateView(LoginRequiredMixin, CreateView):
    model = CallReport
    form_class = CallReportForm
    template_name = "bdm/call_report_form.html"
    success_url = reverse_lazy("bdm:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Call report logged for '{self.object.vessel_owner.company_name}'.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_title"] = "Log Daily Call"
        context["form_subtitle"] = "Record today's calling activity outcome."
        return context


# ---------------------------------------------------------------------------
# Appointment - Create
# ---------------------------------------------------------------------------

class AppointmentCreateView(LoginRequiredMixin, CreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "bdm/appointment_form.html"
    success_url = reverse_lazy("bdm:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Appointment saved for '{self.object.vessel_owner.company_name}'.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_title"] = "Schedule Appointment"
        context["form_subtitle"] = "Log the outcome of a business development meeting."
        return context