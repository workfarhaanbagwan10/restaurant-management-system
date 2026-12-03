from django.db import models
from django.contrib.auth.models import User
from menu.models import MenuItem
from customers.models import Customer

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready for Pickup'),
        ('served', 'Served'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    order_number = models.CharField(max_length=20, unique=True, default='TEMP')
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)
    customer_name = models.CharField(max_length=100)
    items = models.ManyToManyField(MenuItem)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    table_number = models.IntegerField(null=True, blank=True)
    special_instructions = models.TextField(blank=True)
    subtotal = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    estimated_time = models.TimeField(null=True, blank=True)
    actual_completion_time = models.TimeField(null=True, blank=True)
    assigned_staff = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def get_priority_display(self):
        return dict(self.PRIORITY_CHOICES).get(self.priority, self.priority)
    
    def get_status_display(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)
    
    def __str__(self):
        return f"Order {self.order_number} - {self.customer_name or self.customer}"

    def save(self, *args, **kwargs):
        if not self.order_number or self.order_number == 'TEMP':
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)

    def generate_order_number(self):
        from datetime import datetime
        date_str = datetime.now().strftime('%Y%m%d')
        last_order = Order.objects.filter(order_number__startswith=f'ORD{date_str}').order_by('-order_number').first()
        if last_order:
            last_num = int(last_order.order_number[-4:])
            new_num = last_num + 1
        else:
            new_num = 1
        return f'ORD{date_str}{new_num:04d}'

    def calculate_total(self):
        from decimal import Decimal
        order_items = self.orderitem_set.all()
        subtotal = Decimal('0')
        for item in order_items:
            item_total = Decimal(str(item.price)) * Decimal(str(item.quantity))
            subtotal += item_total
        
        tax = subtotal * Decimal('0.1')  # 10% tax
        total = subtotal + tax
        self.subtotal = subtotal
        self.tax = tax
        self.total_amount = total
        self.save()

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    special_instructions = models.TextField(blank=True)

    def __str__(self):
        return f"{self.quantity}x {self.menu_item.name} in Order {self.order.order_number}"

    def save(self, *args, **kwargs):
        if not self.price:
            self.price = self.menu_item.price
        super().save(*args, **kwargs)

class OrderStatusUpdate(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_updates')
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Order {self.order.order_number}: {self.old_status} → {self.new_status}"