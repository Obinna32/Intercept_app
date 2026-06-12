from django.contrib import admin
from .models import BulkProduct, BulkBuyPool, PoolContribution

@admin.register(BulkProduct)
class BulkProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'unit_of_measure', 'current_wholesale_price_per_unit')
    search_fields = ('name', 'unit_of_measure')
    # For a basic build, this price is manually updated by an admin as per our discussion (Option A)
    fieldsets = (
        (None, {
            'fields': ('name', 'unit_of_measure', 'description', 'image')
        }),
        ('Pricing', {
            'fields': ('current_wholesale_price_per_unit',),
            'description': 'This price is manually updated by an Intercept administrator.'
        }),
    )


@admin.register(BulkBuyPool)
class BulkBuyPoolAdmin(admin.ModelAdmin):
    list_display = ('product', 'target_quantity', 'current_quantity', 'is_active', 'is_fulfilled', 'created_at', 'delivery_location')
    list_filter = ('is_active', 'is_fulfilled', 'product__name')
    search_fields = ('product__name', 'creator__username', 'delivery_location')
    raw_id_fields = ('product', 'creator',)
    readonly_fields = ('current_quantity', 'current_amount', 'fulfilled_at', 'created_at') # These should be managed by the system

    # You might want to add custom admin actions here later, e.g., to "fulfill" a pool
    # actions = ['fulfill_selected_pools']
    # def fulfill_selected_pools(self, request, queryset):
    #     # Logic to mark pools as fulfilled, trigger delivery, etc.
    #     queryset.update(is_fulfilled=True, is_active=False, fulfilled_at=timezone.now())
    #     self.message_user(request, f"{queryset.count()} pools were marked as fulfilled.")
    # fulfill_selected_pools.short_description = "Mark selected pools as fulfilled"


@admin.register(PoolContribution)
class PoolContributionAdmin(admin.ModelAdmin):
    list_display = ('pool', 'contributor', 'quantity_contributed', 'amount_contributed', 'contributed_at', 'transaction_id')
    list_filter = ('pool__product__name', 'contributor__username')
    search_fields = ('pool__product__name', 'contributor__username', 'transaction_id')
    raw_id_fields = ('pool', 'contributor',)
    readonly_fields = ('contributed_at',) # This should be set automatically