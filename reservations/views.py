from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Sum
from django.utils import timezone
from .models import Table, Reservation
from orders.models import Order
from payments.models import Payment, Bill
from .forms import ReservationForm

def reservation_list(request):
    reservations = Reservation.objects.all().order_by('date', 'time')
    return render(request, 'reservations/reservation_list.html', {'reservations': reservations})

def table_management(request):
    """Display all tables with their current status and orders"""
    tables = Table.objects.all().order_by('table_number')
    
    # Get current orders for each table
    table_data = []
    today = timezone.now().date()
    
    for table in tables:
        # Check if table has active orders today
        active_orders = Order.objects.filter(
            table_number=table.table_number,
            created_at__date=today
        ).exclude(status__in=['cancelled', 'completed'])
        
        # Check if table has reservations today
        active_reservations = Reservation.objects.filter(
            table=table,
            date=today,
            status__in=['confirmed', 'pending']
        )
        
        # Get payment information for this table
        table_payments = Payment.objects.filter(
            order__table_number=table.table_number,
            order__created_at__date=today
        )
        
        paid_orders = table_payments.filter(status='completed').count()
        total_revenue = table_payments.filter(status='completed').aggregate(
            total=Sum('amount')
        )['total'] or 0
        
        # Determine table status based on real-time data
        if active_orders.exists():
            status = 'occupied'
            status_class = 'status-danger'
        elif active_reservations.exists():
            status = 'reserved'
            status_class = 'status-warning'
        elif not table.is_available:
            status = 'unavailable'
            status_class = 'status-secondary'
        else:
            status = 'available'
            status_class = 'status-success'
        
        table_data.append({
            'table': table,
            'status': status,
            'status_class': status_class,
            'active_orders_count': active_orders.count(),
            'active_reservations_count': active_reservations.count(),
            'has_activity': active_orders.exists() or active_reservations.exists(),
            'current_orders': list(active_orders.values('order_number', 'customer_name', 'status', 'total_amount', 'created_at')),
            'current_reservations': list(active_reservations.values('customer_name', 'time', 'party_size', 'status')),
            'paid_orders_count': paid_orders,
            'total_revenue': total_revenue,
            'pending_payments': table_payments.filter(status='pending').count()
        })
    
    return render(request, 'reservations/table_management.html', {
        'tables': table_data
    })

def table_orders(request, table_id):
    """Show orders for a specific table"""
    table = get_object_or_404(Table, pk=table_id)
    
    # Get today's orders for this table
    today = timezone.now().date()
    orders = Order.objects.filter(
        table_number=table.table_number,
        created_at__date=today
    ).order_by('-created_at')
    
    return render(request, 'reservations/table_orders.html', {
        'table': table,
        'orders': orders
    })

def process_table_payment(request, table_id):
    """Process payment for orders at a specific table"""
    table = get_object_or_404(Table, pk=table_id)
    
    # Get unpaid orders for this table
    today = timezone.now().date()
    unpaid_orders = Order.objects.filter(
        table_number=table.table_number,
        created_at__date=today
    ).exclude(
        payment__status='completed'
    )
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        amount = request.POST.get('amount')
        
        if payment_method and amount and unpaid_orders.exists():
            # Get the first order for the payment (since Payment has OneToOneField to Order)
            first_order = unpaid_orders.first()
            
            # Create payment record linked to the first order
            payment = Payment.objects.create(
                order=first_order,  # ✅ Required field - link to order
                payment_id=f"PAY-{timezone.now().strftime('%Y%m%d%H%M%S')}",
                amount=amount,
                payment_method=payment_method,
                status='processing'
            )
            
            # Update all orders with payment and mark as completed
            for order in unpaid_orders:
                order.status = 'completed'
                # For orders other than the first one, we'll update them differently
                if order.pk != first_order.pk:
                    # We can't link multiple orders to one payment due to OneToOneField
                    # So we'll just mark them as completed
                    order.save()
                else:
                    # First order gets the payment linked
                    order.save()
            
            # Update payment status to completed
            payment.status = 'completed'
            payment.processed_at = timezone.now()
            payment.save()
            
            # Clear the table for new customers
            # Mark all reservations for this table as completed
            Reservation.objects.filter(
                table=table,
                date=today,
                status__in=['confirmed', 'pending']
            ).update(status='completed')
            
            messages.success(request, f'Payment of ${amount} processed successfully for Table {table.table_number}. Table is now available for new customers.')
            
            # Redirect to payment success page
            return render(request, 'reservations/payment_success.html', {
                'table': table,
                'payment_id': payment.payment_id.replace('PAY-', ''),
                'amount': amount,
                'payment_method': payment_method
            })
    
    return render(request, 'reservations/table_payment.html', {
        'table': table,
        'unpaid_orders': unpaid_orders,
        'total_amount': unpaid_orders.aggregate(total=Sum('total_amount'))['total'] or 0
    })

def create_reservation(request):
    if request.method == 'POST':
        form = ReservationForm(request.POST)
        if form.is_valid():
            reservation = form.save()
            messages.success(request, f'Reservation created successfully for {reservation.customer_name}')
            return redirect('reservation_list')
    else:
        form = ReservationForm()
    return render(request, 'reservations/create_reservation.html', {'form': form})

def update_reservation(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    if request.method == 'POST':
        form = ReservationForm(request.POST, instance=reservation)
        if form.is_valid():
            form.save()
            messages.success(request, f'Reservation updated successfully for {reservation.customer_name}')
            return redirect('reservation_list')
    else:
        form = ReservationForm(instance=reservation)
    return render(request, 'reservations/update_reservation.html', {'form': form, 'reservation': reservation})

def delete_reservation(request, pk):
    """Delete reservation and update dashboard in real-time"""
    reservation = get_object_or_404(Reservation, pk=pk)
    
    if request.method == 'POST':
        customer_name = reservation.customer_name
        reservation.delete()
        
        # Return JSON response for AJAX requests
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f'Reservation for {customer_name} cancelled successfully',
                'reservation_id': pk
            })
        
        messages.success(request, f'Reservation for {customer_name} cancelled successfully')
        return redirect('reservation_list')
    
    return render(request, 'reservations/delete_reservation.html', {'reservation': reservation})

def table_list(request):
    tables = Table.objects.all()
    return render(request, 'reservations/table_list.html', {'tables': tables})

def table_availability(request):
    date = request.GET.get('date')
    time = request.GET.get('time')
    party_size = request.GET.get('party_size')
    
    available_tables = []
    if date and time and party_size:
        available_tables = Table.objects.filter(
            capacity__gte=int(party_size),
            is_available=True
        ).exclude(
            reservation__date=date,
            reservation__time=time,
            reservation__status__in=['confirmed', 'pending']
        )
    
    return render(request, 'reservations/table_availability.html', {
        'available_tables': available_tables,
        'date': date,
        'time': time,
        'party_size': party_size
    })
