from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, HealthProfile, StudentProfile

# Register your custom User model with the admin
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'user_type','opay_account_id', 'is_staff', 'is_active', 'date_joined',)
    list_filter = ('user_type', 'is_staff', 'is_active', 'is_superuser',)
    search_fields = ('username', 'email', 'opay_account_id',)
    fieldsets = UserAdmin.fieldsets + (
        ('Intercept Specific Fields', {
            'fields': ('user_type', 'opay_account_id',) # Our custom fields
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Intercept Specific Fields', {
            'fields': ('user_type', 'opay_account_id',),
        }),
    )

@admin.register(HealthProfile)
class HealthProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'has_peptic_ulcer', 'has_diabetes', 'is_lactose_intolerant')
    search_fields = ('user__username',)

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'university')
    search_fields = ('user__username', 'university')