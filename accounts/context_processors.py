from .models import UserSettings


def finance_preferences(request):
    if not request.user.is_authenticated:
        return {"currency_symbol": "₹"}
    currency = UserSettings.objects.filter(user=request.user).values_list("currency", flat=True).first()
    symbol = {"INR": "₹", "USD": "$", "EUR": "€", "GBP": "£"}.get(currency, "₹")
    return {"currency_symbol": symbol}
