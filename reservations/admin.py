from django.contrib import admin
from .models import Table, Reservation

@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ['table_number', 'capacity', 'location', 'is_available']
    list_filter = ['location', 'is_available']
    search_fields = ['table_number']

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['customer_name', 'date', 'time', 'party_size', 'table', 'status']
    list_filter = ['status', 'date', 'table']
    search_fields = ['customer_name', 'customer_email']
    date_hierarchy = 'date'
