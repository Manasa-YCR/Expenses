from django.conf import settings
from django.db import models


class UserSettings(models.Model):
    CURRENCY_CHOICES = [
        ("INR", "Indian Rupee (₹)"),
        ("USD", "US Dollar ($)"),
        ("EUR", "Euro (€)"),
        ("GBP", "British Pound (£)"),
    ]
    THEME_CHOICES = [("light", "Light"), ("dark", "Dark")]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="preferences")
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default="INR")
    theme = models.CharField(max_length=5, choices=THEME_CHOICES, default="light")

    def __str__(self):
        return f"Settings for {self.user.username}"

    @property
    def currency_symbol(self):
        return {"INR": "₹", "USD": "$", "EUR": "€", "GBP": "£"}.get(self.currency, "₹")
