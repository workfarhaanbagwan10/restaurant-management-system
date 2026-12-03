from django.urls import path
from . import views

urlpatterns = [
    path('', views.customer_list, name='customer_list'),
    path('create/', views.create_customer, name='create_customer'),
    path('<int:pk>/', views.customer_detail, name='customer_detail'),
    path('<int:pk>/update/', views.update_customer, name='update_customer'),
    path('<int:pk>/add-loyalty/', views.add_loyalty_points, name='add_loyalty_points'),
    path('analytics/', views.customer_analytics, name='customer_analytics'),
]
