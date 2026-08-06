from django.views.generic import TemplateView, CreateView, UpdateView
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404

from .models import Employee, DocumentVerification, JobPosting
from .forms import EmployeeForm, DocumentVerificationForm, JobPostingForm


class DashboardView(LoginRequiredMixin, TemplateView):
    """
    Central HR Dashboard.
    Shows: total employees, pending document verifications, active job postings.
    """
    template_name = "hr/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        total_employees = Employee.objects.count()
        pending_verifications = DocumentVerification.objects.filter(ready_to_onboard=False).count()
        active_job_postings = JobPosting.objects.filter(is_active=True).count()
        onboard_ready_count = DocumentVerification.objects.filter(ready_to_onboard=True).count()

        recent_employees = Employee.objects.order_by("-created_at")[:6]
        recent_job_postings = JobPosting.objects.order_by("-date_posted")[:6]
        pending_doc_list = DocumentVerification.objects.filter(
            ready_to_onboard=False
        ).select_related("employee")[:6]

        context.update({
            "total_employees": total_employees,
            "pending_verifications": pending_verifications,
            "active_job_postings": active_job_postings,
            "onboard_ready_count": onboard_ready_count,
            "recent_employees": recent_employees,
            "recent_job_postings": recent_job_postings,
            "pending_doc_list": pending_doc_list,
        })
        return context


class EmployeeCreateView(LoginRequiredMixin, CreateView):
    """
    Handles creation of a new Employee.
    NOTE: employee_id is intentionally excluded from the form fields —
    it is auto-generated inside Employee.save(), so users never touch it.
    """
    model = Employee
    form_class = EmployeeForm
    template_name = "hr/employee_form.html"
    success_url = reverse_lazy("hr:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f"Employee registered — Auto-ID stamped: {self.object.employee_id}",
        )
        # Auto-create a linked DocumentVerification record so every new
        # employee immediately enters the verification pipeline.
        DocumentVerification.objects.get_or_create(employee=self.object)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_title"] = "New Crew Intake"
        context["form_subtitle"] = "Register a new employee — Employee ID is auto-stamped on save."
        return context


class DocumentVerificationUpdateView(LoginRequiredMixin, UpdateView):
    """
    Updates the document verification checklist for a specific employee.
    Reached from the dashboard's 'Pending Verifications' list.
    """
    model = DocumentVerification
    form_class = DocumentVerificationForm
    template_name = "hr/document_verification_form.html"

    def get_object(self, queryset=None):
        employee = get_object_or_404(Employee, pk=self.kwargs["employee_pk"])
        obj, _ = DocumentVerification.objects.get_or_create(employee=employee)
        return obj

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Document status updated for {self.object.employee.full_name}.")
        return response

    def get_success_url(self):
        return reverse("hr:dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_title"] = "Document Verification"
        context["form_subtitle"] = f"Verification checklist for {self.object.employee.full_name}."
        context["employee"] = self.object.employee
        return context


class JobPostingCreateView(LoginRequiredMixin, CreateView):
    """
    Handles creation of a new Job Posting (recruitment advertisement).
    job_id is auto-generated inside JobPosting.save().
    """
    model = JobPosting
    form_class = JobPostingForm
    template_name = "hr/job_posting_form.html"
    success_url = reverse_lazy("hr:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Job posting created — ID: {self.object.job_id}")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_title"] = "New Job Posting"
        context["form_subtitle"] = "Advertise an open rank across social channels and the website."
        return context