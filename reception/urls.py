from django.urls import path
from . import views

app_name = "reception"

urlpatterns = [
   path("dashboard/", views.ReceptionDashboardView.as_view(), name="dashboard"),
]