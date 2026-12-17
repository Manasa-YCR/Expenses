from django.contrib import admin
from django.urls import include, path

from expenses.views import dashboard

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("expenses/", include("expenses.urls")),
    path("income/", include("income.urls")),
    path("categories/", include("categories.urls")),
    path("budgets/", include("budgets.urls")),
    path("reports/", include("reports.urls")),
    path("", dashboard, name="home"),
]
