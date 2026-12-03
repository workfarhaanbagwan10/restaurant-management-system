from django.db import models
from django.contrib.auth.models import User

class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    loyalty_points = models.IntegerField(default=0)
    preferred_dietary = models.CharField(max_length=100, blank=True, help_text="e.g., Vegetarian, Vegan, Gluten-free")
    allergies = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

class CustomerPreference(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='preferences')
    menu_item = models.ForeignKey('menu.MenuItem', on_delete=models.CASCADE)
    is_favorite = models.BooleanField(default=False)
    visit_count = models.IntegerField(default=0)
    last_ordered = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.customer.full_name} - {self.menu_item.name}"

class VisitHistory(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='visits')
    visit_date = models.DateTimeField()
    party_size = models.IntegerField()
    table_number = models.IntegerField(null=True, blank=True)
    total_amount = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    order = models.ForeignKey('orders.Order', on_delete=models.SET_NULL, null=True, blank=True)
    reservation = models.ForeignKey('reservations.Reservation', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.customer.full_name} visit on {self.visit_date.strftime('%Y-%m-%d')}"
