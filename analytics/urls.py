from django.urls import path
from . import views

urlpatterns = [
    path('', views.analytics_dashboard, name='analytics_dashboard'),
    path('sales/', views.sales_analytics, name='sales_analytics'),
    path('customers/', views.customer_analytics, name='customer_analytics'),
    path('staff/', views.staff_analytics, name='staff_analytics'),
    path('inventory/', views.inventory_analytics, name='inventory_analytics'),
]
