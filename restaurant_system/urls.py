from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render, redirect
from django.utils import timezone
from django.db.models import Count, Sum
from django.http import JsonResponse
import json
from menu.models import MenuItem
from orders.models import Order, OrderItem
from reservations.models import Reservation
from orders.views import create_order

def dashboard_view(request):
    template = 'admin_dashboard.html' if request.path.startswith('/admin-dashboard') else 'dashboard.html'
    
    # Get real-time stats
    today = timezone.now().date()
    today_orders = Order.objects.filter(created_at__date=today)
    today_reservations = Reservation.objects.filter(date=today)
    
    # TEMP: Get all orders for testing (not just today)
    all_orders = Order.objects.all().order_by('-created_at')[:5]
    
    # Calculate stats
    today_orders_count = today_orders.count()
    today_customers_count = today_orders.values('customer_name').distinct().count()
    today_revenue = today_orders.aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    today_reservations_count = today_reservations.count()
    
    # Get recent orders (using all orders for testing)
    recent_orders = all_orders
    recent_orders_data = []
    for order in recent_orders:
        recent_orders_data.append({
            'id': order.pk,
            'order_number': order.order_number,
            'customer_name': order.customer_name,
            'items_count': order.orderitem_set.count(),
            'total_amount': float(order.total_amount),
            'status': order.status,
            'status_display': order.get_status_display(),
            'time': order.created_at.strftime('%H:%M')
        })
    
    # Debug output
    print(f'DEBUG: Today orders count: {today_orders.count()}')
    print(f'DEBUG: Recent orders count: {recent_orders.count()}')
    print(f'DEBUG: Recent orders data length: {len(recent_orders_data)}')
    print(f'DEBUG: Today date: {today}')
    print(f'DEBUG: All recent orders:')
    for order in recent_orders:
        print(f'  - {order.order_number}: {order.customer_name} - ₹{order.total_amount} - {order.created_at}')
    
    # Get recent reservations
    recent_reservations = today_reservations.order_by('-created_at')[:5]
    recent_reservations_data = []
    for reservation in recent_reservations:
        recent_reservations_data.append({
            'id': reservation.pk,
            'customer_name': reservation.customer_name,
            'party_size': reservation.party_size,
            'time': reservation.time.strftime('%H:%M') if reservation.time else '',
            'status': reservation.status,
            'created_at': reservation.created_at.strftime('%H:%M')
        })
    
    # Get popular items
    popular_items = OrderItem.objects.filter(
        order__created_at__date=today
    ).values('menu_item__name').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # Debug output
    print(f'DEBUG: Popular items count: {popular_items.count()}')
    for item in popular_items:
        print(f'DEBUG: Popular item - {item["menu_item__name"]}: {item["count"]} orders')
    
    context = {
        'today_orders': today_orders_count,
        'today_customers': today_customers_count,
        'today_revenue': today_revenue,
        'reservations': today_reservations_count,
        'recent_orders': recent_orders_data,
        'recent_reservations': recent_reservations,
        'popular_items': popular_items,
        'total_menu_items': MenuItem.objects.count(),
        'recent_orders_data': recent_orders_data,  # Add this for template
        'recent_reservations_data': recent_reservations_data,  # Add this for template
    }
    return render(request, template, context)

def dashboard_stats_api(request):
    """API endpoint for real-time dashboard stats"""
    today = timezone.now().date()
    today_orders = Order.objects.filter(created_at__date=today)
    
    # Calculate stats
    today_orders_count = today_orders.count()
    today_customers_count = today_orders.values('customer_name').distinct().count()
    today_revenue = today_orders.aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    today_reservations_count = Reservation.objects.filter(date=today).count()
    
    # Get recent orders with formatted data
    recent_orders = today_orders.order_by('-created_at')[:5]
    recent_orders_data = []
    for order in recent_orders:
        recent_orders_data.append({
            'id': order.pk,
            'order_number': order.order_number,
            'customer_name': order.customer_name,
            'items_count': order.orderitem_set.count(),
            'total_amount': float(order.total_amount),
            'status': order.status,
            'status_display': order.get_status_display(),
            'time': order.created_at.strftime('%H:%M')
        })
    
    # Get recent reservations with formatted data
    today_reservations = Reservation.objects.filter(date=today)
    recent_reservations = today_reservations.order_by('-created_at')[:5]
    recent_reservations_data = []
    for reservation in recent_reservations:
        recent_reservations_data.append({
            'id': reservation.pk,
            'customer_name': reservation.customer_name,
            'party_size': reservation.party_size,
            'time': reservation.time.strftime('%H:%M') if reservation.time else '',
            'status': reservation.status,
            'created_at': reservation.created_at.strftime('%H:%M')
        })
    
    # Get popular items
    popular_items = OrderItem.objects.filter(
        order__created_at__date=today
    ).values('menu_item__name').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    return JsonResponse({
        'today_orders': today_orders_count,
        'today_customers': today_customers_count,
        'today_revenue': float(today_revenue),
        'reservations': today_reservations_count,
        'recent_orders': recent_orders_data,
        'recent_reservations': recent_reservations_data,
        'popular_items': list(popular_items)
    })

def menu_items_api(request):
    """API endpoint for menu items"""
    menu_items = MenuItem.objects.all()
    items_data = []
    for item in menu_items:
        items_data.append({
            'id': item.pk,
            'name': item.name,
            'description': item.description,
            'price': float(item.price)
        })
    return JsonResponse({
        'menu_items': items_data
    })

def create_order_api(request):
    """API endpoint for creating orders"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Method not allowed'})
    
    try:
        data = json.loads(request.body)
        
        # Create order
        order = Order.objects.create(
            customer_name=data.get('customer_name', ''),
            table_number=data.get('table_number', ''),
            special_instructions=data.get('special_instructions', ''),
            status='pending'
        )
        
        # Add order items
        for item_data in data.get('items', []):
            menu_item = MenuItem.objects.get(pk=item_data['menu_item_id'])
            OrderItem.objects.create(
                order=order,
                menu_item=menu_item,
                quantity=item_data['quantity'],
                price=menu_item.price
            )
        
        # Calculate total immediately after adding items
        order.calculate_total()
        
        # Refresh the order object to get the calculated values
        order.refresh_from_db()
        
        return JsonResponse({
            'success': True,
            'order_number': order.order_number,
            'order_id': order.pk,
            'total_amount': float(order.total_amount)
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

def delete_order_api(request, order_id):
    """API endpoint for deleting orders"""
    if request.method != 'DELETE':
        return JsonResponse({'success': False, 'error': 'Method not allowed'})
    
    try:
        order = Order.objects.get(pk=order_id)
        order_number = order.order_number
        order.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'Order {order_number} deleted successfully'
        })
        
    except Order.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Order not found'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

def delete_reservation_api(request, reservation_id):
    """API endpoint for deleting reservations"""
    if request.method != 'DELETE':
        return JsonResponse({'success': False, 'error': 'Method not allowed'})
    
    try:
        reservation = Reservation.objects.get(pk=reservation_id)
        customer_name = reservation.customer_name
        reservation.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'Reservation for {customer_name} deleted successfully'
        })
        
    except Reservation.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Reservation not found'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

def order_detail_api(request, order_id):
    """API endpoint for individual order details"""
    try:
        order = Order.objects.get(pk=order_id)
        
        # Get order items
        order_items = order.orderitem_set.all()
        items_data = []
        for item in order_items:
            items_data.append({
                'menu_item_name': item.menu_item.name,
                'quantity': item.quantity,
                'price': float(item.price)
            })
        
        return JsonResponse({
            'order_number': order.order_number,
            'customer_name': order.customer_name,
            'table_number': order.table_number,
            'status': order.status,
            'status_display': order.get_status_display(),
            'total_amount': float(order.total_amount),
            'created_at': order.created_at.strftime('%Y-%m-%d %H:%M'),
            'special_instructions': order.special_instructions,
            'items': items_data
        })
        
    except Order.DoesNotExist:
        return JsonResponse({
            'error': 'Order not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'error': str(e)
        }, status=500)

def orders_list_api(request):
    """API endpoint for orders list"""
    try:
        # Get today's orders only (to match dashboard)
        today = timezone.now().date()
        orders = Order.objects.filter(created_at__date=today).order_by('-created_at')
        orders_data = []
        for order in orders:
            orders_data.append({
                'pk': order.pk,
                'order_number': order.order_number,
                'customer_name': order.customer_name,
                'items_count': order.orderitem_set.count(),
                'total_amount': float(order.total_amount),
                'status': order.status,
                'status_display': order.get_status_display(),
                'created_at': order.created_at.strftime('%Y-%m-%d %H:%M')
            })
        
        return JsonResponse({
            'orders': orders_data
        })
        
    except Exception as e:
        return JsonResponse({
            'error': str(e)
        }, status=500)

def available_tables_api(request):
    """API endpoint for available tables"""
    today = timezone.now().date()
    
    # Get all tables
    tables = Table.objects.all()
    available_tables = []
    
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
        
        # Table is available if no active orders or reservations
        if not active_orders.exists() and not active_reservations.exists() and table.is_available:
            available_tables.append({
                'id': table.pk,
                'table_number': table.table_number,
                'capacity': table.capacity,
                'location': table.get_location_display(),
                'is_available': table.is_available
            })
    
    return JsonResponse({
        'tables': available_tables
    })

def home_redirect(request):
    return redirect('/dashboard/')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('admin-dashboard/', dashboard_view, name='admin_dashboard'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('api/dashboard-stats/', dashboard_stats_api, name='dashboard_stats_api'),
    path('api/menu-items/', menu_items_api, name='menu_items_api'),
    path('api/available-tables/', available_tables_api, name='available_tables_api'),
    path('api/create-order/', create_order_api, name='create_order_api'),
    path('api/delete-order/<int:order_id>/', delete_order_api, name='delete_order_api'),
    path('api/delete-reservation/<int:reservation_id>/', delete_reservation_api, name='delete_reservation_api'),
    path('api/orders/<int:order_id>/', order_detail_api, name='order_detail_api'),
    path('api/orders-list/', orders_list_api, name='orders_list_api'),
    path('menu/', include('menu.urls')),
    path('order/', create_order),
    path('orders/', include('orders.urls')),
    path('reservations/', include('reservations.urls')),
    path('customers/', include('customers.urls')),
    path('staff/', include('staff.urls')),
    path('payments/', include('payments.urls')),
    path('inventory/', include('inventory.urls')),
    path('analytics/', include('analytics.urls')),
    path('notifications/', include('notifications.urls')),
    path('feedback/', include('feedback.urls')),
    path('', home_redirect),  # root URL redirects to dashboard
]