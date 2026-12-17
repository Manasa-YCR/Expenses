import csv
from datetime import datetime, timedelta
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from expenses.models import Expense
from income.models import Income


def _report_dates(request):
    today = timezone.localdate()
    start, end = request.GET.get("start"), request.GET.get("end")
    period = request.GET.get("period", "month")
    if not start:
        if period == "day":
            start = today
        elif period == "week":
            start = today - timedelta(days=today.weekday())
        elif period == "year":
            start = today.replace(month=1, day=1)
        else:
            start = today.replace(day=1)
    else:
        start = datetime.strptime(start, "%Y-%m-%d").date()
    if not end:
        end = today
    else:
        end = datetime.strptime(end, "%Y-%m-%d").date()
    return start, end


@login_required
def report_view(request):
    try:
        start, end = _report_dates(request)
    except ValueError:
        start, end = timezone.localdate().replace(day=1), timezone.localdate()
    expenses = Expense.objects.filter(user=request.user, date__range=(start, end)).select_related("category")
    incomes = Income.objects.filter(user=request.user, date__range=(start, end))
    category_rows = list(expenses.values("category__name").annotate(total=Sum("amount")).order_by("-total"))
    expense_total = expenses.aggregate(total=Sum("amount"))["total"] or Decimal("0")
    income_total = incomes.aggregate(total=Sum("amount"))["total"] or Decimal("0")
    if request.GET.get("format") == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="moneywise-report-{start}-{end}.csv"'
        writer = csv.writer(response)
        writer.writerow(["Date", "Type", "Title", "Category", "Payment Method", "Amount"])
        for expense in expenses:
            writer.writerow([expense.date, "Expense", expense.title, expense.category.name, expense.get_payment_method_display(), expense.amount])
        for income in incomes:
            writer.writerow([income.date, "Income", income.source, "Income", "", income.amount])
        return response
    return render(
        request,
        "reports/report.html",
        {
            "start": start,
            "end": end,
            "period": request.GET.get("period", "month"),
            "expenses": expenses,
            "incomes": incomes,
            "expense_total": expense_total,
            "income_total": income_total,
            "balance": income_total - expense_total,
            "category_rows": category_rows,
        },
    )
