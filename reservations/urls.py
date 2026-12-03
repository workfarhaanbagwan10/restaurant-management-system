from django.urls import path
from . import views

urlpatterns = [
    path('', views.reservation_list, name='reservation_list'),
    path('create/', views.create_reservation, name='create_reservation'),
    path('<int:pk>/update/', views.update_reservation, name='update_reservation'),
    path('<int:pk>/delete/', views.delete_reservation, name='delete_reservation'),
    path('table-management/', views.table_management, name='table_management'),
    path('table/<int:table_id>/orders/', views.table_orders, name='table_orders'),
    path('table/<int:table_id>/payment/', views.process_table_payment, name='process_table_payment'),
]
