from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display  = ['username', 'plain_password', 'email', 'first_name', 'last_name', 'role', 'city', 'is_staff']
    list_display_links = ['username']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    fieldsets = UserAdmin.fieldsets + (
        ('Profil', {'fields': ('role', 'photo', 'bio', 'city', 'phone')}),
        ('🔑 Mot de passe visible', {'fields': ('plain_password',)}),
    )
