# company/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, HttpResponse
from django.contrib.auth import login
from django.views.decorators.http import require_POST
from django.utils import timezone

from .models import Department, EmployeeProfile, Task
from .forms import DepartmentForm, UserRegisterForm, TaskForm


def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('department_list')
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})


def is_manager(user):
    return hasattr(user, 'profile') and user.profile.role == 'manager'


@login_required
def department_list(request):
    departments = Department.objects.all()
    return render(request, 'company/department_list.html', {
        'departments': departments,
    })


@login_required
def department_detail(request, pk):
    department = get_object_or_404(Department, pk=pk)
    employees = department.employees.select_related('user')
    all_departments = Department.objects.all()
    all_employees = EmployeeProfile.objects.select_related('user')

    return render(request, 'company/department_detail.html', {
        'department': department,
        'employees': employees,
        'all_departments': all_departments,
        'all_employees': all_employees,
    })


@login_required
def department_create(request):
    if not is_manager(request.user):
        return HttpResponseForbidden('Only managers can create departments.')

    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            department = form.save()
            if request.headers.get('HX-Request'):
                # Return the new row for the table
                return render(request, 'company/partials/department_row.html', {
                    'department': department
                })
            return redirect('department_list')
    else:
        form = DepartmentForm()

    template = (
        'company/partials/department_form.html'
        if request.headers.get('HX-Request')
        else 'company/department_form.html'
    )
    return render(request, template, {'form': form})


@login_required
def department_update(request, pk):
    if not is_manager(request.user):
        return HttpResponseForbidden('Only managers can edit departments.')

    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            department = form.save()
            if request.headers.get('HX-Request'):
                # Replace the existing row
                return render(request, 'company/partials/department_row.html', {
                    'department': department
                })
            return redirect('department_list')
    else:
        form = DepartmentForm(instance=department)

    template = (
        'company/partials/department_form.html'
        if request.headers.get('HX-Request')
        else 'company/department_form.html'
    )
    return render(request, template, {'form': form, 'department': department})


@login_required
@require_POST
def department_delete(request, pk):
    if not is_manager(request.user):
        return HttpResponseForbidden('Only managers can delete departments.')
    department = get_object_or_404(Department, pk=pk)
    department.delete()
    if request.headers.get('HX-Request'):
        # HTMX: row will be removed from DOM
        return HttpResponse('')
    return redirect('department_list')


@login_required
@require_POST
def join_department(request, pk):
    """
    Employees can join a department ONLY if they do not already belong to one.
    Managers cannot join departments via this view.
    """
    department = get_object_or_404(Department, pk=pk)
    profile = request.user.profile

    if profile.role != 'employee':
        return HttpResponseForbidden('Only employees can join departments.')

    # Only allow join if employee has no department yet
    if profile.department is None:
        profile.department = department
        profile.save()

    if request.headers.get('HX-Request'):
        return render(request, 'company/partials/join_status.html', {
            'profile': profile,
            'department': department
        })

    return redirect('department_detail', pk=pk)


@login_required
@require_POST
def move_employee(request):
    """
    Managers can move employees from one department to another.
    This is manager-only functionality.
    """
    if not is_manager(request.user):
        return HttpResponseForbidden('Only managers can move employees.')

    employee_id = request.POST.get('employee_id')
    department_id = request.POST.get('department_id')

    employee = get_object_or_404(EmployeeProfile, id=employee_id)
    new_department = get_object_or_404(Department, id=department_id)

    employee.department = new_department
    employee.save()

    if request.headers.get('HX-Request'):
        # Re-render the table for the department currently being viewed
        department = new_department
        employees = department.employees.select_related('user')
        return render(request, 'company/partials/employee_table.html', {
            'department': department,
            'employees': employees
        })

    return redirect('department_detail', pk=new_department.pk)


# ─────────────────────────────────────────────
# TASK VIEWS
# ─────────────────────────────────────────────

@login_required
def assign_task(request, employee_id):
    """
    Manager view:
    - See all tasks for a specific employee
    - Assign a new task to that employee
    """
    # Only managers can assign tasks
    if not is_manager(request.user):
        return HttpResponseForbidden('Only managers can assign tasks.')

    # We work with EmployeeProfile here (your existing model)
    employee_profile = get_object_or_404(
        EmployeeProfile,
        id=employee_id,
        role='employee'
    )
    employee_user = employee_profile.user  # actual auth User

    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.assigned_to = employee_user
            task.assigned_by = request.user
            task.save()
            # Stay on same page after assigning
            return redirect('assign_task', employee_id=employee_profile.id)
    else:
        form = TaskForm()

    tasks = (
        Task.objects.filter(assigned_to=employee_user)
        .order_by('is_completed', '-created_at')
    )

    context = {
        'employee': employee_profile,
        'tasks': tasks,
        'form': form,
    }
    return render(request, 'company/assign_task.html', context)


@login_required
def my_tasks(request):
    """
    Employee view:
    - See all tasks assigned to the logged-in user (request.user)
    - Mark them done / not done
    """
    tasks = (
        Task.objects.filter(assigned_to=request.user)
        .order_by('is_completed', '-created_at')
    )
    return render(request, 'company/my_tasks.html', {'tasks': tasks})


@login_required
def toggle_task_completion(request, task_id):
    """
    Employee toggles completion status of a task.
    Managers will see the updated status.
    """
    task = get_object_or_404(Task, id=task_id, assigned_to=request.user)

    if request.method == 'POST':
        task.is_completed = not task.is_completed
        if task.is_completed:
            task.completed_at = timezone.now()
        else:
            task.completed_at = None
        task.save()

    return redirect('my_tasks')
