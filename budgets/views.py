from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from expenses.models import Expense
from .forms import BudgetForm
from .models import Budget


@login_required
def budget_list(request):
    today = timezone.localdate()
    month = today.replace(day=1)
    budgets = Budget.objects.filter(user=request.user, month=month).select_related("category")
    records = []
    for budget in budgets:
        expenses = Expense.objects.filter(user=request.user, date__year=month.year, date__month=month.month)
        if budget.category_id:
            expenses = expenses.filter(category_id=budget.category_id)
        spent = expenses.aggregate(total=Sum("amount"))["total"] or Decimal("0")
        remaining = budget.amount - spent
        percent = min(int(spent / budget.amount * 100), 100)
        records.append({"budget": budget, "spent": spent, "remaining": remaining, "percent": percent, "warning": spent >= budget.amount * Decimal("0.8")})
    return render(request, "budgets/list.html", {"records": records, "month": month})


@login_required
def budget_create(request):
    form = BudgetForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Budget saved.")
        return redirect("budgets:list")
    return render(request, "shared/form.html", {"form": form, "title": "Set a budget", "cancel_url": "budgets:list"})


@login_required
def budget_edit(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    form = BudgetForm(request.POST or None, instance=budget, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Budget updated.")
        return redirect("budgets:list")
    return render(request, "shared/form.html", {"form": form, "title": "Edit budget", "cancel_url": "budgets:list"})


@login_required
def budget_delete(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    if request.method == "POST":
        budget.delete()
        messages.success(request, "Budget deleted.")
        return redirect("budgets:list")
    return render(request, "shared/confirm_delete.html", {"object": budget, "cancel_url": "budgets:list"})
