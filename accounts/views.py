from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum

from .models import Vendor, Transaction, TransactionStatusChoices


class AccountsDashboardView(LoginRequiredMixin, TemplateView):
    """
    Central Accounts / Finance Dashboard.
    Surfaces:
      - Recent transactions
      - Active vendors
      - Total pending payouts and total completed expenses
    """
    template_name = "accounts/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # ---- Recent Transactions ----
        recent_transactions = (
            Transaction.objects.select_related("mode_of_payment")
            .order_by("-transaction_date", "-created_at")[:15]
        )

        # ---- Active Vendors ----
        active_vendors = Vendor.objects.filter(is_active=True).order_by("vendor_name")

        # ---- Financial Aggregates ----
        pending_total = (
            Transaction.objects.filter(status=TransactionStatusChoices.PENDING)
            .aggregate(total=Sum("amount"))["total"] or 0
        )
        completed_total = (
            Transaction.objects.filter(status=TransactionStatusChoices.COMPLETED)
            .aggregate(total=Sum("amount"))["total"] or 0
        )
        failed_count = Transaction.objects.filter(status=TransactionStatusChoices.FAILED).count()

        pending_count = Transaction.objects.filter(status=TransactionStatusChoices.PENDING).count()
        total_transactions = Transaction.objects.count()

        context.update({
            "recent_transactions": recent_transactions,
            "active_vendors": active_vendors,
            "active_vendors_count": active_vendors.count(),
            "pending_total": pending_total,
            "completed_total": completed_total,
            "failed_count": failed_count,
            "pending_count": pending_count,
            "total_transactions": total_transactions,
        })
        return context