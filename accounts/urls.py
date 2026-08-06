from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("dashboard/", views.AccountsDashboardView.as_view(), name="dashboard"),
]