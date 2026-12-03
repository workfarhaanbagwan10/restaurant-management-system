from django.urls import path
from . import views

urlpatterns = [
    path('', views.inventory_dashboard, name='inventory_dashboard'),
    path('ingredients/', views.ingredient_list, name='ingredient_list'),
    path('transactions/', views.transaction_list, name='transaction_list'),
    path('suppliers/', views.supplier_list, name='supplier_list'),
    path('alerts/', views.alert_list, name='alert_list'),
]
