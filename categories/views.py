from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoryForm
from .models import Category, ensure_default_categories


@login_required
def category_list(request):
    ensure_default_categories(request.user)
    categories = Category.objects.filter(user=request.user).annotate(expense_count=Count("expenses"))
    return render(request, "categories/list.html", {"categories": categories, "form": CategoryForm()})


@login_required
def category_create(request):
    form = CategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        category = form.save(commit=False)
        category.user = request.user
        try:
            category.save()
        except IntegrityError:
            form.add_error("name", "A category with this name already exists.")
        else:
            messages.success(request, "Category added.")
            return redirect("categories:list")
    return render(request, "shared/form.html", {"form": form, "title": "Add category", "cancel_url": "categories:list"})


@login_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == "POST" and form.is_valid():
        try:
            form.save()
        except IntegrityError:
            form.add_error("name", "A category with this name already exists.")
        else:
            messages.success(request, "Category updated.")
            return redirect("categories:list")
    return render(request, "shared/form.html", {"form": form, "title": "Edit category", "cancel_url": "categories:list"})


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == "POST":
        if category.expenses.exists() or category.budgets.exists():
            messages.error(request, "This category is in use. Reassign or remove its transactions and budgets first.")
        else:
            category.delete()
            messages.success(request, "Category deleted.")
        return redirect("categories:list")
    return render(request, "shared/confirm_delete.html", {"object": category, "cancel_url": "categories:list"})
