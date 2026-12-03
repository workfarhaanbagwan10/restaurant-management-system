from django.db import models
from django.contrib.auth.models import User
from orders.models import Order
from reservations.models import Reservation
from customers.models import Customer

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('order_status', 'Order Status Update'),
        ('reservation', 'Reservation Update'),
        ('payment', 'Payment Confirmation'),
        ('promotion', 'Promotional'),
        ('reminder', 'Reminder'),
        ('alert', 'Alert'),
    ]
    
    CHANNELS = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('push', 'Push Notification'),
        ('in_app', 'In-App'),
    ]
    
    recipient = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    channel = models.CharField(max_length=10, choices=CHANNELS)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_sent = models.BooleanField(default=False)
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Optional related objects
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"{self.subject} - {self.recipient.full_name}"

class EmailTemplate(models.Model):
    name = models.CharField(max_length=100, unique=True)
    subject_template = models.CharField(max_length=200)
    body_template = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class SMSTemplate(models.Model):
    name = models.CharField(max_length=100, unique=True)
    message_template = models.TextField(max_length=160)  # SMS limit
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class NotificationPreference(models.Model):
    customer = models.OneToOneField(Customer, on_delete=models.CASCADE, related_name='notification_preferences')
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    order_updates = models.BooleanField(default=True)
    reservation_updates = models.BooleanField(default=True)
    promotional_messages = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Preferences for {self.customer.full_name}"
