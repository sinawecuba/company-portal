from django import forms
from django.contrib.auth.models import User
from .models import Department, EmployeeProfile, Task


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'description']


class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=EmployeeProfile.ROLE_CHOICES)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
            EmployeeProfile.objects.filter(user=user).update(
                role=self.cleaned_data['role']
            )
        return user


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'input',
                'placeholder': 'Task title',
            }),
            'description': forms.Textarea(attrs={
                'rows': 3,
                'class': 'input',
                'placeholder': 'Optional description…',
            }),
        }
