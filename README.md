# Moneywise — Daily Expenses Manager

A Django and SQLite personal-finance app with private user accounts, expense and income tracking, categories, budgets, reports, and a responsive dashboard.

## Run locally

Python 3.10+ is recommended. From this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and register an account. The Django admin is available at [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/).

## Features

- Account registration, login/logout, profile settings, currency/theme preferences, and password change.
- User-scoped expenses, income, categories, and monthly/category budgets.
- Search and filtering for expenses, income, and combined transactions.
- Dashboard totals and charts calculated from saved transactions.
- Date-range reports with CSV export.
- Default expense categories created for each account.

Bootstrap, Bootstrap Icons, Chart.js, and the font are loaded from CDNs. An internet connection is needed for those frontend assets.

## Production note

Before deploying, move `SECRET_KEY` to an environment variable, set `DEBUG = False`, configure `ALLOWED_HOSTS`, and serve static files through a production web server. The included settings are for local development.

## Tests

```powershell
python manage.py test
```
