from django.urls import path
from . import views

urlpatterns = [
    path('', views.order_list, name='order_list'),
    path('create/', views.create_order, name='create_order'),
    path('<int:pk>/', views.order_detail, name='order_detail'),
    path('<int:pk>/update-status/', views.update_order_status, name='update_order_status'),
    path('<int:pk>/add-item/', views.add_order_item, name='add_order_item'),
    path('<int:pk>/delete-item/<int:item_id>/', views.delete_order_item, name='delete_order_item'),
    path('kitchen/', views.kitchen_view, name='kitchen_view'),
    path('analytics/', views.order_analytics, name='order_analytics'),
]
