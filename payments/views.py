from django.shortcuts import render
from .models import Payment, Bill, Discount, Refund

def payment_list(request):
    payments = Payment.objects.all()
    return render(request, 'payments/payment_list.html', {'payments': payments})

def process_payment(request):
    return render(request, 'payments/process_payment.html')

def bill_list(request):
    bills = Bill.objects.all()
    return render(request, 'payments/bill_list.html', {'bills': bills})

def discount_list(request):
    discounts = Discount.objects.all()
    return render(request, 'payments/discount_list.html', {'discounts': discounts})

def refund_list(request):
    refunds = Refund.objects.all()
    return render(request, 'payments/refund_list.html', {'refunds': refunds})
