# orders_deliveries/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('link/dashboard/', views.link_dashboard, name='link_dashboard'),
    path('link/task/<int:pk>/accept/', views.link_accept_task, name='link_accept_task'),
    path('link/task/<int:pk>/pickup/', views.link_pickup_task, name='link_pickup_task'),
    path('link/task/<int:pk>/complete/', views.link_complete_task, name='link_complete_task'),
    # path('link/earnings/', views.link_earnings, name='link_earnings'), # For later
]