from django.contrib import admin
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display   = ('id', 'email', 'full_name', 'role', 'is_active', 'is_staff', 'date_joined')
    list_filter    = ('role', 'is_active', 'is_staff', 'date_joined')
    search_fields  = ('email', 'full_name')
    ordering       = ('-date_joined',)
    readonly_fields = ('date_joined',)

    fieldsets = (
        ('Basic Info', {
            'fields': ('email', 'full_name', 'password')
        }),
        ('Permissions', {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Important Dates', {
            'fields': ('date_joined',)
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'full_name', 'password1', 'password2', 'role', 'is_active', 'is_staff'),
        }),
    )

    filter_horizontal = ('groups', 'user_permissions')