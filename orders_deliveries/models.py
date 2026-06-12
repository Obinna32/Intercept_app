from django.db import models
from users.models import User # Assuming User is in users.models
from meals.models import Meal
from bulk_buys.models import BulkBuyPool, BulkProduct # Assuming these are defined

class Order(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("preparing", "Preparing"),
        ("ready", "Ready for Pickup/Delivery"),
        ("out_for_delivery", "Out for Delivery"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    order_type = models.CharField(max_length=20, choices=[("meal", "Meal"), ("bulk", "Bulk Buy")])
    vendor = models.ForeignKey('vendors.Vendor', on_delete=models.SET_NULL, null=True, blank=True, related_name='vendor_orders') # For meals
    bulk_pool = models.ForeignKey(BulkBuyPool, on_delete=models.SET_NULL, null=True, blank=True, related_name='bulk_orders') # For bulk
    
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_address = models.CharField(max_length=255) # Student's chosen delivery location
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    placed_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    
    opay_transaction_id = models.CharField(max_length=200, blank=True, null=True) # Main OPay transaction ID for the order

    def __str__(self):
        return f"Order {self.id} by {self.user.username} - {self.status}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    meal = models.ForeignKey(Meal, on_delete=models.SET_NULL, null=True, blank=True)
    bulk_product = models.ForeignKey(BulkProduct, on_delete=models.SET_NULL, null=True, blank=True) # For bulk pool distribution
    
    quantity = models.DecimalField(max_digits=10, decimal_places=2) # e.g., 2 plates, 5 kg
    price_at_order = models.DecimalField(max_digits=8, decimal_places=2) # Price when ordered
    
    # Customizations for meals
    notes = models.TextField(blank=True, help_text="e.g., 'no onions', 'extra sauce'")

    def __str__(self):
        if self.meal:
            return f"{self.quantity}x {self.meal.name} in Order {self.order.id}"
        elif self.bulk_product:
            return f"{self.quantity} {self.bulk_product.unit_of_measure} of {self.bulk_product.name} in Order {self.order.id}"
        return f"Item in Order {self.order.id}"


class LinkProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='link_profile')
    is_active = models.BooleanField(default=True)
    # Could add verification fields like ID upload, etc.
    # We'll just assume they have an OPay account from the User model

    def __str__(self):
        return f"Link Profile for {self.user.username}"

class DeliveryTask(models.Model):
    STATUS_CHOICES = (
        ("assigned", "Assigned"),
        ("picked_up", "Picked Up"),
        ("in_transit", "In Transit"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    )
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='delivery_task') # Each order gets one task
    assigned_link = models.ForeignKey(LinkProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='delivery_tasks')
    pickup_location = models.CharField(max_length=255, help_text="Vendor location or bulk warehouse")
    delivery_location = models.CharField(max_length=255) # Copied from order
    fee = models.DecimalField(max_digits=6, decimal_places=2) # Flat fee as discussed
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="assigned")
    assigned_at = models.DateTimeField(auto_now_add=True)
    picked_up_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Delivery Task for Order {self.order.id} - {self.status}"