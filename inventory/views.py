from django.shortcuts import render
from .models import Ingredient, InventoryTransaction, StockAlert, Supplier

def inventory_dashboard(request):
    ingredients = Ingredient.objects.all()
    alerts = StockAlert.objects.filter(is_resolved=False)
    return render(request, 'inventory/dashboard.html', {'ingredients': ingredients, 'alerts': alerts})

def ingredient_list(request):
    ingredients = Ingredient.objects.all()
    return render(request, 'inventory/ingredient_list.html', {'ingredients': ingredients})

def transaction_list(request):
    transactions = InventoryTransaction.objects.all()
    return render(request, 'inventory/transaction_list.html', {'transactions': transactions})

def supplier_list(request):
    suppliers = Supplier.objects.all()
    return render(request, 'inventory/supplier_list.html', {'suppliers': suppliers})

def alert_list(request):
    alerts = StockAlert.objects.all()
    return render(request, 'inventory/alert_list.html', {'alerts': alerts})
