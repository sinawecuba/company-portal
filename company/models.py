# company/models.py

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class EmployeeProfile(models.Model):
    ROLE_CHOICES = [
        ('manager', 'Manager'),
        ('employee', 'Employee'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='employee'
    )
    photo = models.ImageField(
        upload_to='profiles/',
        null=True,
        blank=True,
        help_text="Upload a profile picture for this user."
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='employees'
    )

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


class Task(models.Model):
    """
    A task that a manager assigns to an employee (User).
    The employee can mark it as completed. The manager can see the status.
    """
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    # The employee who must do the task
    assigned_to = models.ForeignKey(
        User,
        related_name='tasks',
        on_delete=models.CASCADE
    )
    # The manager who created the task
    assigned_by = models.ForeignKey(
        User,
        related_name='assigned_tasks',
        on_delete=models.CASCADE
    )

    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} → {self.assigned_to.username}"


@receiver(post_save, sender=User)
def create_employee_profile(sender, instance, created, **kwargs):
    if created:
        EmployeeProfile.objects.create(user=instance)
