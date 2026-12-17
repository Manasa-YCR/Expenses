from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Budget(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="budgets")
    category = models.ForeignKey("categories.Category", on_delete=models.CASCADE, null=True, blank=True, related_name="budgets")
    month = models.DateField(help_text="Use the first day of the budget month.")
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])

    class Meta:
        ordering = ["-month", "category__name"]
        constraints = [
            models.UniqueConstraint(fields=["user", "month"], condition=models.Q(category__isnull=True), name="unique_monthly_budget_per_user"),
            models.UniqueConstraint(fields=["user", "month", "category"], condition=models.Q(category__isnull=False), name="unique_category_budget_per_month"),
        ]

    def __str__(self):
        return f"{self.category or 'Monthly'} budget — {self.month:%b %Y}"
