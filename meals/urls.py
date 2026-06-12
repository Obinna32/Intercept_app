# meals/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('vendors/', views.vendor_list, name='vendor_list'),
    path('vendors/<int:pk>/menu/', views.vendor_menu, name='vendor_menu'),
    path('order/add/<int:meal_id>/', views.add_to_order, name='add_to_order'), # For adding a single meal to a session-based cart
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/remove/<int:meal_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:meal_id>/', views.update_cart_item, name='update_cart_item'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-history/', views.order_history, name='order_history'), # For later
]