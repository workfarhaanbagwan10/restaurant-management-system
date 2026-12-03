from django.shortcuts import render
from django.db.models import Sum, Count, Avg
from django.utils import timezone
from .models import DailySales, PopularItem, CustomerAnalytics, StaffPerformance
from orders.models import Order
from customers.models import Customer

def analytics_dashboard(request):
    today = timezone.now().date()
    today_orders = Order.objects.filter(created_at__date=today)
    total_revenue = today_orders.aggregate(total=Sum('total_amount'))['total'] or 0
    
    context = {
        'today_orders': today_orders.count(),
        'total_revenue': total_revenue,
        'total_customers': Customer.objects.count(),
    }
    return render(request, 'analytics/dashboard.html', context)

def sales_analytics(request):
    daily_sales = DailySales.objects.all().order_by('-date')[:30]
    return render(request, 'analytics/sales.html', {'daily_sales': daily_sales})

def customer_analytics(request):
    top_customers = Customer.objects.annotate(
        total_spent=Sum('visits__total_amount')
    ).order_by('-total_spent')[:10]
    return render(request, 'analytics/customers.html', {'top_customers': top_customers})

def staff_analytics(request):
    performances = StaffPerformance.objects.all().order_by('-date')[:30]
    return render(request, 'analytics/staff.html', {'performances': performances})

def inventory_analytics(request):
    return render(request, 'analytics/inventory.html')
