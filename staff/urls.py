from django.urls import path
from . import views

urlpatterns = [
    path('', views.staff_list, name='staff_list'),
    path('create/', views.create_staff, name='create_staff'),
    path('<int:pk>/', views.staff_detail, name='staff_detail'),
    path('schedule/', views.schedule_view, name='schedule_view'),
    path('performance/', views.performance_view, name='performance_view'),
]
