from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import redirect, render

from categories.models import ensure_default_categories
from .forms import PreferencesForm, ProfileForm, RegistrationForm
from .models import UserSettings


def register(request):
    if request.user.is_authenticated:
        return redirect("expenses:dashboard")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        UserSettings.objects.get_or_create(user=user)
        ensure_default_categories(user)
        login(request, user)
        messages.success(request, "Your account is ready. Welcome to Moneywise!")
        return redirect("expenses:dashboard")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    preferences, _ = UserSettings.objects.get_or_create(user=request.user)
    profile_form = ProfileForm(request.POST or None, instance=request.user, prefix="profile")
    preferences_form = PreferencesForm(request.POST or None, instance=preferences, prefix="preferences")
    if request.method == "POST":
        if "save_profile" in request.POST and profile_form.is_valid():
            profile_form.save()
            messages.success(request, "Profile updated.")
            return redirect("accounts:profile")
        if "save_preferences" in request.POST and preferences_form.is_valid():
            preferences_form.save()
            messages.success(request, "Preferences updated.")
            return redirect("accounts:profile")
    return render(
        request,
        "accounts/profile.html",
        {"profile_form": profile_form, "preferences_form": preferences_form},
    )


@login_required
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Password changed successfully.")
        return redirect("accounts:profile")
    return render(request, "accounts/password.html", {"form": form})
