from django.db import models
from django.contrib.auth.models import User
from orders.models import Order
from customers.models import Customer
from menu.models import MenuItem

class DailySales(models.Model):
    date = models.DateField(unique=True)
    total_orders = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_customers = models.IntegerField(default=0)
    average_order_value = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    
    def __str__(self):
        return f"Sales for {self.date}"

class PopularItem(models.Model):
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    date = models.DateField()
    order_count = models.IntegerField(default=0)
    total_quantity = models.IntegerField(default=0)
    revenue = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    
    class Meta:
        unique_together = ['menu_item', 'date']
    
    def __str__(self):
        return f"{self.menu_item.name} - {self.date}"

class HourlySales(models.Model):
    date = models.DateField()
    hour = models.IntegerField()  # 0-23
    order_count = models.IntegerField(default=0)
    revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    class Meta:
        unique_together = ['date', 'hour']
    
    def __str__(self):
        return f"{self.date} - {self.hour}:00"

class CustomerAnalytics(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    date = models.DateField()
    total_orders = models.IntegerField(default=0)
    total_spent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    average_order_value = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    
    class Meta:
        unique_together = ['customer', 'date']
    
    def __str__(self):
        return f"{self.customer.full_name} - {self.date}"

class StaffPerformance(models.Model):
    staff_user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    orders_processed = models.IntegerField(default=0)
    revenue_generated = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    average_order_time = models.TimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['staff_user', 'date']
    
    def __str__(self):
        return f"{self.staff_user.get_full_name()} - {self.date}"
