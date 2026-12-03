from django.urls import path
from . import views

urlpatterns = [
    path('', views.payment_list, name='payment_list'),
    path('process/', views.process_payment, name='process_payment'),
    path('bills/', views.bill_list, name='bill_list'),
    path('discounts/', views.discount_list, name='discount_list'),
    path('refunds/', views.refund_list, name='refund_list'),
]
