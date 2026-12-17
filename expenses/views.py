import json
from datetime import date, timedelta
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date

from accounts.models import UserSettings
from budgets.models import Budget
from categories.models import Category, ensure_default_categories
from income.models import Income
from .forms import ExpenseForm
from .models import Expense


def _filtered_expenses(request):
    queryset = Expense.objects.filter(user=request.user).select_related("category")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    payment = request.GET.get("payment", "")
    start = request.GET.get("start", "")
    end = request.GET.get("end", "")
    if query:
        queryset = queryset.filter(title__icontains=query) | queryset.filter(description__icontains=query)
        queryset = queryset.filter(user=request.user).select_related("category")
    if category.isdigit():
        queryset = queryset.filter(category_id=category)
    if payment:
        queryset = queryset.filter(payment_method=payment)
    if parse_date(start):
        queryset = queryset.filter(date__gte=parse_date(start))
    if parse_date(end):
        queryset = queryset.filter(date__lte=parse_date(end))
    return queryset


@login_required
def dashboard(request):
    ensure_default_categories(request.user)
    today = timezone.localdate()
    month_start = today.replace(day=1)
    expenses = Expense.objects.filter(user=request.user)
    incomes = Income.objects.filter(user=request.user)
    total_expense = expenses.aggregate(total=Sum("amount"))["total"] or Decimal("0")
    total_income = incomes.aggregate(total=Sum("amount"))["total"] or Decimal("0")
    today_total = expenses.filter(date=today).aggregate(total=Sum("amount"))["total"] or Decimal("0")
    month_total = expenses.filter(date__gte=month_start, date__lte=today).aggregate(total=Sum("amount"))["total"] or Decimal("0")
    monthly_labels = []
    monthly_expenses = []
    monthly_income = []
    for offset in range(5, -1, -1):
        month_index = today.month - 1 - offset
        year = today.year + month_index // 12
        month = month_index % 12 + 1
        month_date = date(year, month, 1)
        month_end = date(year + (month == 12), 1 if month == 12 else month + 1, 1) - timedelta(days=1)
        monthly_labels.append(month_date.strftime("%b"))
        monthly_expenses.append(float(expenses.filter(date__gte=month_date, date__lte=month_end).aggregate(v=Sum("amount"))["v"] or 0))
        monthly_income.append(float(incomes.filter(date__gte=month_date, date__lte=month_end).aggregate(v=Sum("amount"))["v"] or 0))
    categories = list(
        Category.objects.filter(user=request.user, expenses__date__gte=month_start, expenses__date__lte=today)
        .annotate(total=Sum("expenses__amount"))
        .values("name", "total")
        .order_by("-total")
    )
    budget = Budget.objects.filter(user=request.user, month=month_start, category__isnull=True).first()
    user_settings, _ = UserSettings.objects.get_or_create(user=request.user)
    return render(
        request,
        "expenses/dashboard.html",
        {
            "total_expense": total_expense,
            "total_income": total_income,
            "balance": total_income - total_expense,
            "transaction_count": expenses.count() + incomes.count(),
            "today_total": today_total,
            "month_total": month_total,
            "recent_expenses": expenses.select_related("category")[:5],
            "chart_labels": json.dumps(monthly_labels),
            "chart_expenses": json.dumps(monthly_expenses),
            "chart_income": json.dumps(monthly_income),
            "category_labels": json.dumps([item["name"] for item in categories]),
            "category_values": json.dumps([float(item["total"] or 0) for item in categories]),
            "budget": budget,
            "currency": user_settings.get_currency_display().split(" ")[-1].strip("()"),
        },
    )


@login_required
def expense_list(request):
    ensure_default_categories(request.user)
    page = Paginator(_filtered_expenses(request), 12).get_page(request.GET.get("page"))
    return render(
        request,
        "expenses/list.html",
        {
            "page_obj": page,
            "categories": Category.objects.filter(user=request.user),
            "payment_choices": Expense.PAYMENT_METHODS,
        },
    )


@login_required
def expense_create(request):
    ensure_default_categories(request.user)
    form = ExpenseForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        expense = form.save(commit=False)
        expense.user = request.user
        expense.save()
        messages.success(request, "Expense added.")
        return redirect("expenses:list")
    return render(request, "shared/form.html", {"form": form, "title": "Add expense", "cancel_url": "expenses:list"})


@login_required
def expense_edit(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    form = ExpenseForm(request.POST or None, instance=expense, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Expense updated.")
        return redirect("expenses:list")
    return render(request, "shared/form.html", {"form": form, "title": "Edit expense", "cancel_url": "expenses:list"})


@login_required
def expense_detail(request, pk):
    expense = get_object_or_404(Expense.objects.select_related("category"), pk=pk, user=request.user)
    return render(
        request,
        "shared/transaction_detail.html",
        {"item": expense, "title": expense.title, "kind": "Expense", "edit_url": "expenses:edit", "delete_url": "expenses:delete"},
    )


@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == "POST":
        expense.delete()
        messages.success(request, "Expense deleted.")
        return redirect("expenses:list")
    return render(request, "shared/confirm_delete.html", {"object": expense, "cancel_url": "expenses:list"})


@login_required
def transaction_list(request):
    query = request.GET.get("q", "").strip()
    kind = request.GET.get("type", "")
    start, end = request.GET.get("start", ""), request.GET.get("end", "")
    expense_rows = Expense.objects.filter(user=request.user).select_related("category")
    income_rows = Income.objects.filter(user=request.user)
    if query:
        expense_rows = expense_rows.filter(title__icontains=query)
        income_rows = income_rows.filter(source__icontains=query)
    if parse_date(start):
        expense_rows, income_rows = expense_rows.filter(date__gte=parse_date(start)), income_rows.filter(date__gte=parse_date(start))
    if parse_date(end):
        expense_rows, income_rows = expense_rows.filter(date__lte=parse_date(end)), income_rows.filter(date__lte=parse_date(end))
    ordering = request.GET.get("sort", "newest")
    items = []
    if kind != "income":
        items += [{"id": x.pk, "title": x.title, "category": x.category.name, "kind": "Expense", "amount": x.amount, "date": x.date, "payment": x.get_payment_method_display(), "view_url": "expenses:detail", "edit_url": "expenses:edit", "delete_url": "expenses:delete", "url_id": x.pk} for x in expense_rows]
    if kind != "expense":
        items += [{"id": x.pk, "title": x.source, "category": "Income", "kind": "Income", "amount": x.amount, "date": x.date, "payment": "—", "view_url": "income:detail", "edit_url": "income:edit", "delete_url": "income:delete", "url_id": x.pk} for x in income_rows]
    items.sort(key=lambda item: (item["date"], item["id"]), reverse=ordering != "oldest")
    return render(request, "expenses/transactions.html", {"transactions": items, "type_filter": kind})
