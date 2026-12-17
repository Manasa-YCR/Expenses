from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date

from .forms import IncomeForm
from .models import Income


@login_required
def income_list(request):
    rows = Income.objects.filter(user=request.user)
    query = request.GET.get("q", "").strip()
    if query:
        rows = rows.filter(source__icontains=query)
    start, end = request.GET.get("start", ""), request.GET.get("end", "")
    if parse_date(start):
        rows = rows.filter(date__gte=parse_date(start))
    if parse_date(end):
        rows = rows.filter(date__lte=parse_date(end))
    return render(request, "income/list.html", {"page_obj": Paginator(rows, 12).get_page(request.GET.get("page"))})


@login_required
def income_create(request):
    form = IncomeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        income = form.save(commit=False)
        income.user = request.user
        income.save()
        messages.success(request, "Income added.")
        return redirect("income:list")
    return render(request, "shared/form.html", {"form": form, "title": "Add income", "cancel_url": "income:list"})


@login_required
def income_edit(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    form = IncomeForm(request.POST or None, instance=income)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Income updated.")
        return redirect("income:list")
    return render(request, "shared/form.html", {"form": form, "title": "Edit income", "cancel_url": "income:list"})


@login_required
def income_detail(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    return render(
        request,
        "shared/transaction_detail.html",
        {"item": income, "title": income.source, "kind": "Income", "edit_url": "income:edit", "delete_url": "income:delete"},
    )


@login_required
def income_delete(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    if request.method == "POST":
        income.delete()
        messages.success(request, "Income deleted.")
        return redirect("income:list")
    return render(request, "shared/confirm_delete.html", {"object": income, "cancel_url": "income:list"})
