from django.contrib import admin
from .models import MealCategory, Meal

@admin.register(MealCategory)
class MealCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)

@admin.register(Meal)
class MealAdmin(admin.ModelAdmin):
    list_display = ('name', 'vendor', 'category', 'base_price', 'intercept_price', 'is_available')
    list_filter = ('vendor', 'category', 'is_available', 'tags')
    search_fields = ('name', 'vendor__name', 'description')
    raw_id_fields = ('vendor',) # Use a raw ID field for vendor for better performance with many vendors
    # Using JSONField for tags, display them nicely
    # fieldsets can be customized further for better layout
    fieldsets = (
        (None, {
            'fields': ('vendor', 'category', 'name', 'description', 'image')
        }),
        ('Pricing & Availability', {
            'fields': ('base_price', 'intercept_price', 'is_available')
        }),
        ('Therapeutic Wallet Tags', {
            'fields': ('tags',),
            'description': 'Enter tags as a JSON list, e.g., ["high_sugar", "spicy", "lactose"]'
        }),
    )