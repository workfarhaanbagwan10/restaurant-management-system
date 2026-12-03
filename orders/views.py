from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, Count
from django.utils import timezone
from .models import Order, OrderItem, OrderStatusUpdate
from .forms import OrderForm, OrderItemForm, OrderStatusUpdateForm
from menu.models import MenuItem

def order_list(request):
    orders = Order.objects.all().order_by('-created_at')
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, 'orders/order_list.html', {'orders': orders, 'status_filter': status_filter})

def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    order_items = order.orderitem_set.all()
    status_updates = order.status_updates.all().order_by('-timestamp')
    return render(request, 'orders/order_detail.html', {
        'order': order,
        'order_items': order_items,
        'status_updates': status_updates
    })

def create_order(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save()
            messages.success(request, f'Order {order.order_number} created successfully')
            return redirect('order_detail', pk=order.pk)
    else:
        form = OrderForm()
        # Get menu items for quick order
        menu_items = MenuItem.objects.all()
        return render(request, 'orders/create_order.html', {'form': form, 'menu_items': menu_items})

def update_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        form = OrderStatusUpdateForm(request.POST)
        if form.is_valid():
            old_status = order.status
            new_status = form.cleaned_data['new_status']
            notes = form.cleaned_data['notes']
            
            order.status = new_status
            if new_status == 'completed':
                order.actual_completion_time = timezone.now().time()
            order.save()
            
            OrderStatusUpdate.objects.create(
                order=order,
                old_status=old_status,
                new_status=new_status,
                updated_by=request.user if request.user.is_authenticated else None,
                notes=notes
            )
            
            # Check if this is an AJAX request
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'new_status': new_status,
                    'new_status_label': dict(order.STATUS_CHOICES).get(new_status, new_status.title())
                })
            
            messages.success(request, f'Order {order.order_number} status updated to {new_status}')
            return redirect('order_detail', pk=order.pk)
    else:
        form = OrderStatusUpdateForm(initial={'new_status': order.status})
    return render(request, 'orders/update_status.html', {'form': form, 'order': order})

def add_order_item(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        form = OrderItemForm(request.POST)
        if form.is_valid():
            order_item = form.save(commit=False)
            order_item.order = order
            
            # Set price from menu item if not provided
            if not order_item.price:
                order_item.price = order_item.menu_item.price
                
            order_item.save()
            order.calculate_total()
            
            # Refresh order from database to get updated data
            order.refresh_from_db()
            
            messages.success(request, f'Added {order_item.menu_item.name} to order')
            return redirect('order_detail', pk=order.pk)
    else:
        form = OrderItemForm()
    
    # Get all menu items for the dropdown
    menu_items = MenuItem.objects.all()
    order_items = order.orderitem_set.all()
    
    return render(request, 'orders/add_item.html', {
        'form': form, 
        'order': order,
        'menu_items': menu_items,
        'order_items': order_items
    })

def delete_order_item(request, item_id):
    """API endpoint for deleting individual order items"""
    if request.method != 'DELETE':
        return JsonResponse({'success': False, 'error': 'Method not allowed'})
    
    try:
        order_item = OrderItem.objects.get(pk=item_id)
        order_id = order_item.order.pk
        item_name = order_item.menu_item.name
        
        # Delete the order item
        order_item.delete()
        
        # Recalculate order total
        order = Order.objects.get(pk=order_id)
        order.calculate_total()
        
        return JsonResponse({
            'success': True,
            'message': f'Item "{item_name}" deleted successfully'
        })
        
    except OrderItem.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Order item not found'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

def kitchen_view(request):
    orders = Order.objects.filter(status__in=['confirmed', 'preparing']).order_by('priority', 'created_at')
    return render(request, 'orders/kitchen_view.html', {'orders': orders})

def order_analytics(request):
    today = timezone.now().date()
    today_orders = Order.objects.filter(created_at__date=today)
    
    status_counts = Order.objects.values('status').annotate(count=Count('id'))
    daily_revenue = Order.objects.filter(created_at__date=today, status='completed').aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    
    return render(request, 'orders/analytics.html', {
        'today_orders': today_orders,
        'status_counts': status_counts,
        'daily_revenue': daily_revenue
    })