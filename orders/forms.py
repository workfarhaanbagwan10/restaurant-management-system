from django import forms
from .models import Order, OrderItem, OrderStatusUpdate
from menu.models import MenuItem
from customers.models import Customer

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer', 'customer_name', 'table_number', 'priority', 'special_instructions', 'estimated_time', 'assigned_staff']
        widgets = {
            'estimated_time': forms.TimeInput(attrs={'type': 'time'}),
            'special_instructions': forms.Textarea(attrs={'rows': 3}),
        }

class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ['menu_item', 'quantity', 'price', 'special_instructions']
        widgets = {
            'special_instructions': forms.Textarea(attrs={'rows': 2}),
            'price': forms.NumberInput(attrs={'step': '0.01', 'readonly': True}),
        }

class OrderStatusUpdateForm(forms.Form):
    new_status = forms.ChoiceField(
        choices=[
            ('pending', 'Pending'),
            ('confirmed', 'Confirmed'),
            ('preparing', 'Preparing'),
            ('ready', 'Ready for Pickup'),
            ('served', 'Served'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'})
    )
