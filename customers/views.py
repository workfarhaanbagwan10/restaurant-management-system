from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count
from .models import Customer, CustomerPreference, VisitHistory
from .forms import CustomerForm, CustomerPreferenceForm

def customer_list(request):
    customers = Customer.objects.all().order_by('last_name', 'first_name')
    return render(request, 'customers/customer_list.html', {'customers': customers})

def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    visit_history = customer.visits.all().order_by('-visit_date')
    preferences = customer.preferences.all()
    total_spent = customer.visits.aggregate(total=Sum('total_amount'))['total'] or 0
    return render(request, 'customers/customer_detail.html', {
        'customer': customer,
        'visit_history': visit_history,
        'preferences': preferences,
        'total_spent': total_spent
    })

def create_customer(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save()
            messages.success(request, f'Customer {customer.full_name} created successfully')
            return redirect('customer_detail', pk=customer.pk)
    else:
        form = CustomerForm()
    return render(request, 'customers/create_customer.html', {'form': form})

def update_customer(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Customer updated successfully')
            return redirect('customer_detail', pk=customer.pk)
    else:
        form = CustomerForm(instance=customer)
    return render(request, 'customers/update_customer.html', {'form': form, 'customer': customer})

def add_loyalty_points(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        points = int(request.POST.get('points', 0))
        customer.loyalty_points += points
        customer.save()
        messages.success(request, f'Added {points} loyalty points to {customer.full_name}')
        return redirect('customer_detail', pk=customer.pk)
    return render(request, 'customers/add_loyalty_points.html', {'customer': customer})

def customer_analytics(request):
    top_customers = Customer.objects.annotate(
        total_spent=Sum('visits__total_amount'),
        visit_count=Count('visits')
    ).order_by('-total_spent')[:10]
    
    recent_customers = Customer.objects.order_by('-created_at')[:10]
    loyalty_leaders = Customer.objects.order_by('-loyalty_points')[:10]
    
    return render(request, 'customers/analytics.html', {
        'top_customers': top_customers,
        'recent_customers': recent_customers,
        'loyalty_leaders': loyalty_leaders
    })
