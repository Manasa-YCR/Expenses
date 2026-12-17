from django import forms

from categories.models import Category
from .models import Budget


class BudgetForm(forms.ModelForm):
    month = forms.DateField(
        input_formats=["%Y-%m", "%Y-%m-%d"],
        widget=forms.DateInput(attrs={"type": "month"}, format="%Y-%m"),
    )

    class Meta:
        model = Budget
        fields = ("month", "category", "amount")
        widgets = {"month": forms.DateInput(attrs={"type": "month"})}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.fields["category"].queryset = Category.objects.filter(user=user)
        self.fields["category"].required = False

    def clean_month(self):
        value = self.cleaned_data["month"]
        return value.replace(day=1)

    def clean(self):
        cleaned = super().clean()
        month, category = cleaned.get("month"), cleaned.get("category")
        if month and Budget.objects.filter(user=self.user, month=month, category=category).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("A budget already exists for this month and category.")
        return cleaned

    def save(self, commit=True):
        self.instance.user = self.user
        return super().save(commit)
