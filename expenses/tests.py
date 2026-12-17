from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from budgets.models import Budget
from accounts.models import UserSettings
from categories.models import Category, ensure_default_categories
from income.models import Income
from .models import Expense


class FinanceWorkflowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="maya", password="StrongPass123!")
        self.other_user = User.objects.create_user(username="alex", password="StrongPass123!")
        ensure_default_categories(self.user)
        ensure_default_categories(self.other_user)
        self.category = Category.objects.get(user=self.user, name="Food")
        self.other_category = Category.objects.get(user=self.other_user, name="Food")
        self.client.force_login(self.user)

    def test_dashboard_and_module_pages_render(self):
        urls = [
            reverse("expenses:dashboard"),
            reverse("expenses:list"),
            reverse("expenses:transactions"),
            reverse("income:list"),
            reverse("categories:list"),
            reverse("budgets:list"),
            reverse("reports:index"),
            reverse("accounts:profile"),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_registration_creates_private_defaults_and_starts_session(self):
        client = Client()
        response = client.post(
            reverse("accounts:register"),
            {
                "username": "newmember",
                "email": "newmember@example.com",
                "password1": "A-strong-password-9021",
                "password2": "A-strong-password-9021",
            },
        )
        self.assertRedirects(response, reverse("expenses:dashboard"))
        user = User.objects.get(username="newmember")
        self.assertTrue(client.session.get("_auth_user_id"))
        self.assertTrue(user.expense_categories.filter(name="Food").exists())
        self.assertTrue(hasattr(user, "preferences"))

    def test_expense_create_edit_and_delete(self):
        response = self.client.post(
            reverse("expenses:add"),
            {
                "title": "Lunch",
                "amount": "18.50",
                "category": self.category.pk,
                "date": "2026-12-10",
                "payment_method": "upi",
                "description": "Team lunch",
                "notes": "",
            },
        )
        self.assertRedirects(response, reverse("expenses:list"))
        expense = Expense.objects.get(title="Lunch", user=self.user)
        self.assertEqual(expense.amount, Decimal("18.50"))
        self.assertEqual(
            self.client.post(
                reverse("expenses:edit", args=[expense.pk]),
                {
                    "title": "Lunch out",
                    "amount": "20",
                    "category": self.category.pk,
                    "date": "2026-12-10",
                    "payment_method": "card",
                    "description": "",
                    "notes": "",
                },
            ).status_code,
            302,
        )
        self.assertEqual(Expense.objects.get(pk=expense.pk).title, "Lunch out")
        self.assertEqual(self.client.post(reverse("expenses:delete", args=[expense.pk])).status_code, 302)
        self.assertFalse(Expense.objects.filter(pk=expense.pk).exists())

    def test_user_cannot_read_or_change_another_users_expense(self):
        expense = Expense.objects.create(
            user=self.other_user,
            title="Private",
            amount=Decimal("12.00"),
            category=self.other_category,
            date=date(2026, 12, 1),
        )
        self.assertEqual(self.client.get(reverse("expenses:detail", args=[expense.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("expenses:edit", args=[expense.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("expenses:delete", args=[expense.pk])).status_code, 404)

    def test_transactions_table_links_to_income_and_expense_details(self):
        expense = Expense.objects.create(
            user=self.user,
            title="Coffee",
            amount=Decimal("4.25"),
            category=self.category,
            date=date(2026, 12, 4),
        )
        income = Income.objects.create(
            user=self.user,
            source="Gift",
            amount=Decimal("30"),
            date=date(2026, 12, 5),
        )
        response = self.client.get(reverse("expenses:transactions"))
        self.assertContains(response, reverse("expenses:detail", args=[expense.pk]))
        self.assertContains(response, reverse("income:detail", args=[income.pk]))
        self.assertEqual(self.client.get(reverse("income:detail", args=[income.pk])).status_code, 200)

    def test_selected_currency_is_used_across_pages(self):
        UserSettings.objects.filter(user=self.user).update(currency="USD")
        self.assertContains(self.client.get(reverse("expenses:dashboard")), "$0.00")
        self.assertContains(self.client.get(reverse("reports:index")), "$0.00")

    def test_income_budget_and_csv_report(self):
        response = self.client.post(
            reverse("income:add"),
            {"source": "Salary", "amount": "2500", "date": "2026-12-02", "description": "Monthly salary"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Income.objects.filter(user=self.user, source="Salary").exists())
        response = self.client.post(
            reverse("budgets:add"),
            {"month": "2026-12", "category": "", "amount": "1000"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Budget.objects.filter(user=self.user, month=date(2026, 12, 1), category__isnull=True).exists())
        csv_response = self.client.get(reverse("reports:index"), {"format": "csv", "period": "month"})
        self.assertEqual(csv_response["Content-Type"], "text/csv")
        self.assertIn(b"Salary", csv_response.content)

    def test_category_with_expenses_cannot_be_deleted(self):
        Expense.objects.create(
            user=self.user,
            title="Groceries",
            amount=Decimal("45"),
            category=self.category,
            date=date(2026, 12, 3),
        )
        response = self.client.post(reverse("categories:delete", args=[self.category.pk]))
        self.assertRedirects(response, reverse("categories:list"))
        self.assertTrue(Category.objects.filter(pk=self.category.pk).exists())
