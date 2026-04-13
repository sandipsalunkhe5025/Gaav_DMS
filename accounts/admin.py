"""accounts/admin.py"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display    = ('username', 'get_full_name', 'role', 'village_name', 'phone', 'is_approved', 'date_joined')
    list_filter     = ('role', 'is_approved', 'village_name')
    search_fields   = ('username', 'first_name', 'last_name', 'phone', 'email')
    ordering        = ('-date_joined',)
    list_editable   = ('is_approved',)

    fieldsets = UserAdmin.fieldsets + (
        ('Village Info', {'fields': ('role', 'phone', 'village_name', 'address', 'is_approved', 'profile_pic')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Village Info', {'fields': ('role', 'phone', 'village_name', 'address', 'is_approved')}),
    )

    actions = ['approve_users']

    @admin.action(description='Approve selected users')
    def approve_users(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f"{updated} user(s) approved.")
