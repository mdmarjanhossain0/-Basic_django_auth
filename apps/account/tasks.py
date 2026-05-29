# apps.account/tasks.py
from celery import shared_task
from decimal import Decimal

@shared_task
def balance_calculation_tasks():
    from apps.account.models import Account
    from apps.account.services.balance_service import calculate_balance
    accounts = Account.objects.all()
    for account in accounts:
        new_balance, total_recharges, total_expenses = calculate_balance(account)
        print(f"Calculated new balance for {account.email}: {new_balance}")
        account.balance = new_balance
        account.staticstics = {
            "total_recharges": float(total_recharges) if isinstance(total_recharges, Decimal) else total_recharges,
            "total_expenses": float(total_expenses) if isinstance(total_expenses, Decimal) else total_expenses
        }
        account.save()