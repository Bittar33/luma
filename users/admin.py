from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from unfold.admin import ModelAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    list_display = ('username', 'email', 'is_business_owner', 'is_staff', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_business_owner', 'date_joined')
    search_fields = ('username', 'email', 'phone_number')
    ordering = ('-date_joined',)
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('is_business_owner', 'phone_number', 'profile_picture', 'firebase_uid')
        }),
    )
