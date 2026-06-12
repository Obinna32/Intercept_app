from django.contrib import admin
from .models import Order, OrderItem, LinkProfile, DeliveryTask

# Inline for Order Items allows managing items directly within the Order admin page
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0 # Don't show extra empty forms
    raw_id_fields = ('meal', 'bulk_product') # Use raw ID for better performance

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'order_type', 'total_amount', 'status', 'placed_at', 'delivery_address')
    list_filter = ('order_type', 'status', 'vendor', 'placed_at')
    search_fields = ('user__username', 'delivery_address', 'opay_transaction_id', 'vendor__name')
    raw_id_fields = ('user', 'vendor', 'bulk_pool',)
    readonly_fields = ('placed_at', 'delivered_at', 'total_amount') # Total amount should be calculated by system
    inlines = [OrderItemInline] # Embed OrderItems in Order admin view

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'meal', 'bulk_product', 'quantity', 'price_at_order')
    search_fields = ('order__id', 'meal__name', 'bulk_product__name')
    raw_id_fields = ('order', 'meal', 'bulk_product',)
    # Typically, OrderItems are managed via OrderInline, but explicit registration allows standalone access

@admin.register(LinkProfile)
class LinkProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('user__username',)

@admin.register(DeliveryTask)
class DeliveryTaskAdmin(admin.ModelAdmin):
    list_display = ('order', 'assigned_link', 'status', 'fee', 'assigned_at', 'completed_at')
    list_filter = ('status', 'assigned_link')
    search_fields = ('order__id', 'assigned_link__user__username', 'pickup_location', 'delivery_location')
    raw_id_fields = ('order', 'assigned_link',)
    readonly_fields = ('assigned_at', 'picked_up_at', 'completed_at') # These are system-managed timestamps