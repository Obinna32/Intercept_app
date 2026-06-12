from django.db import models
from users.models import User # Assuming User is in users.models

# Clarification point from earlier: "Wholesale Partner Management"
# For now, let's assume `BulkProduct` represents items available from
# a general wholesale market that `Intercept` (or its designated agents) manages prices for.
# If actual market traders become 'vendors' for bulk, we'd link to `Vendor` model.

class BulkProduct(models.Model):
    name = models.CharField(max_length=200, unique=True)
    unit_of_measure = models.CharField(max_length=50, 
                                       help_text="e.g., 'kg', 'bag', 'crate'")
    current_wholesale_price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='bulk_product_images/', blank=True, null=True)

    def __str__(self):
        return self.name

class BulkBuyPool(models.Model):
    product = models.ForeignKey(BulkProduct, on_delete=models.CASCADE, related_name='pools')
    # Creator of the pool (optional, could just be started by anyone)
    creator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_pools')
    target_quantity = models.DecimalField(max_digits=10, decimal_places=2) # e.g., 50 kg
    current_quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    target_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True) # Calculated or set
    current_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    is_fulfilled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    fulfilled_at = models.DateTimeField(blank=True, null=True)
    # For bulk-buy, we might need a delivery address associated with the pool fulfillment
    delivery_location = models.CharField(max_length=255, help_text="Specific campus/hostel for bulk pickup")

    def __str__(self):
        return f"Pool for {self.product.name} ({self.current_quantity}/{self.target_quantity} {self.product.unit_of_measure})"

class PoolContribution(models.Model):
    pool = models.ForeignKey(BulkBuyPool, on_delete=models.CASCADE, related_name='contributions')
    contributor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pool_contributions')
    quantity_contributed = models.DecimalField(max_digits=10, decimal_places=2)
    amount_contributed = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=200, blank=True, null=True) # OPay transaction ID
    contributed_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.contributor.username} contributed {self.quantity_contributed} {self.pool.product.unit_of_measure} to {self.pool.product.name} pool"