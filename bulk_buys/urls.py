# bulk_buys/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.bulk_product_list, name='bulk_product_list'),
    path('pools/', views.bulk_pool_list, name='bulk_pool_list'),
    path('pools/create/', views.bulk_pool_create, name='bulk_pool_create'),
    path('pools/<int:pk>/', views.bulk_pool_detail, name='bulk_pool_detail'), # Add this line
    path('pools/<int:pk>/contribute/', views.bulk_pool_contribute, name='bulk_pool_contribute'), # Add this line
]