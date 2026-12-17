from django.conf import settings
from django.db import models

DEFAULT_CATEGORIES = [
    "Food",
    "Transportation",
    "Education",
    "Shopping",
    "Entertainment",
    "Healthcare",
    "Bills",
    "Travel",
    "Others",
]


class Category(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="expense_categories")
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=240, blank=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["user", "name"], name="unique_category_per_user"),
        ]

    def __str__(self):
        return self.name


def ensure_default_categories(user):
    Category.objects.bulk_create(
        [Category(user=user, name=name) for name in DEFAULT_CATEGORIES],
        ignore_conflicts=True,
    )
