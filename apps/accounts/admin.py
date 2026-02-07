from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("BURO RBAC", {"fields": ("department", "is_department_admin")}),
    )
    list_display = ("username", "email", "department", "is_department_admin", "is_staff", "is_superuser")
    list_filter = ("department", "is_department_admin", "is_staff", "is_superuser")
