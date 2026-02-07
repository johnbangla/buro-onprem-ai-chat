from django.contrib import admin
from .models import Table, Column, JoinRule

@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ("name", "domain")
    search_fields = ("name", "domain")

@admin.register(Column)
class ColumnAdmin(admin.ModelAdmin):
    list_display = ("table", "name", "dtype", "is_sensitive")
    list_filter = ("is_sensitive", "table__domain")
    search_fields = ("table__name", "name", "description")

@admin.register(JoinRule)
class JoinRuleAdmin(admin.ModelAdmin):
    list_display = ("left_table", "left_column", "right_table", "right_column", "join_type")
    search_fields = ("left_table__name", "right_table__name", "note")
