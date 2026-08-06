from django.urls import path
from . import views

app_name = "hr"

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),
    path("employees/create/", views.EmployeeCreateView.as_view(), name="employee-create"),
    path("employees/<int:employee_pk>/verification/", views.DocumentVerificationUpdateView.as_view(), name="document-verification"),
    path("job-postings/create/", views.JobPostingCreateView.as_view(), name="job-posting-create"),
]