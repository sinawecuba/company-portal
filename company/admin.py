from django.contrib import admin
from .models import Department, EmployeeProfile, Task


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'department')
    list_filter = ('role', 'department')


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'assigned_to', 'assigned_by', 'is_completed', 'created_at')
    list_filter = ('is_completed', 'assigned_by', 'assigned_to')
    search_fields = ('title', 'description', 'assigned_to__username', 'assigned_by__username')
