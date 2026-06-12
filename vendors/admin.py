from django.contrib import admin
from .models import Vendor

@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'is_verified', 'university', 'contact_email', 'contact_phone')
    list_filter = ('is_verified', 'university')
    search_fields = ('name', 'user__username', 'university', 'contact_email')
    # You might want to make 'certification_proof' read-only after initial upload,
    # or ensure it's handled properly for security.
    fieldsets = (
        (None, {
            'fields': ('user', 'name', 'description', 'university')
        }),
        ('Contact Information', {
            'fields': ('contact_email', 'contact_phone')
        }),
        ('Verification', {
            'fields': ('certification_proof', 'is_verified'),
            'description': 'Admin must review certification proof and manually verify the vendor.'
        }),
    )