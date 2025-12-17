from django.urls import path
from . import views

urlpatterns = [
    path('', views.department_list, name='department_list'),
    path('departments/<int:pk>/', views.department_detail, name='department_detail'),

    path('departments/create/', views.department_create, name='department_create'),
    path('departments/<int:pk>/update/', views.department_update, name='department_update'),
    path('departments/<int:pk>/delete/', views.department_delete, name='department_delete'),

    path('departments/<int:pk>/join/', views.join_department, name='join_department'),
    path('departments/move-employee/', views.move_employee, name='move_employee'),

    # NEW: Task features
    path('employees/<int:employee_id>/tasks/', views.assign_task, name='assign_task'),
    path('my-tasks/', views.my_tasks, name='my_tasks'),
    path('tasks/<int:task_id>/toggle/', views.toggle_task_completion, name='toggle_task_completion'),
]
