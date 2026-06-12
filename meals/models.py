from django.db import models
from vendors.models import Vendor

class MealCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Meal(models.Model):
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name='meals')
    category = models.ForeignKey(MealCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='meals')
    name = models.CharField(max_length=200)
    description = models.TextField()
    base_price = models.DecimalField(max_digits=8, decimal_places=2)
    # Discounted price specifically for Intercept users
    intercept_price = models.DecimalField(max_digits=8, decimal_places=2) 
    image = models.ImageField(upload_to='meal_images/', blank=True, null=True)
    
    # Therapeutic Wallet Tags (Standardized format)
    tags = models.JSONField(default=list, blank=True, null=True, 
                            help_text="List of tags like ['high_sugar', 'spicy', 'lactose', 'gluten_free']")
    
    is_available = models.BooleanField(default=True) # Vendor can toggle availability

    def __str__(self):
        return f"{self.name} by {self.vendor.name}"