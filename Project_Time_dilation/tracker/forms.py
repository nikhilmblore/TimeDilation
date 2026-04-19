# tracker/forms.py
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from datetime import datetime
from .models import TimeEntry, TaskCategory, Project, Task

class SignUpForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField(required=False)
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists.")
        return username

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")

        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Passwords do not match.")

        if p1:
            validate_password(p1)
        return cleaned_data

class TimeEntryForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        now = timezone.localtime()
        datetime_value = now.strftime('%Y-%m-%dT%H:%M')
        datetime_value_end = (now + timezone.timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M')
        self.fields['start_time'].initial = datetime_value
        self.fields['end_time'].initial = datetime_value_end
        if self.user:
            self.fields['category'].queryset = TaskCategory.objects.filter(owner=self.user)
            self.fields['project'].queryset = Project.objects.filter(owner=self.user)
            self.fields['tasks'].queryset = Task.objects.filter(owner=self.user)

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_time')
        end = cleaned_data.get('end_time')
        if start and end and end <= start:
            raise forms.ValidationError('End date/time must be later than start date/time.')
        if start and timezone.is_naive(start):
            cleaned_data['start_time'] = timezone.make_aware(start)
        if end and timezone.is_naive(end):
            cleaned_data['end_time'] = timezone.make_aware(end)
        return cleaned_data

    class Meta:
        model = TimeEntry
        fields = ['category', 'tasks', 'project', 'start_time', 'end_time']
        widgets = {
            'start_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'w-full rounded-2xl border border-violet-500/20 bg-slate-950 px-4 py-3 text-slate-100 outline-none transition focus:border-violet-500 focus:ring-2 focus:ring-violet-500/30',
            }),
            'end_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'w-full rounded-2xl border border-violet-500/20 bg-slate-950 px-4 py-3 text-slate-100 outline-none transition focus:border-violet-500 focus:ring-2 focus:ring-violet-500/30',
            }),
            'tasks': forms.SelectMultiple(attrs={
                'class': 'w-full rounded-2xl border border-violet-500/20 bg-slate-950 px-4 py-3 text-slate-100 outline-none transition focus:border-violet-500 focus:ring-2 focus:ring-violet-500/30',
            }),
            'category': forms.Select(attrs={
                'class': 'w-full rounded-2xl border border-violet-500/20 bg-slate-950 px-4 py-3 text-slate-100 outline-none transition focus:border-violet-500 focus:ring-2 focus:ring-violet-500/30',
            }),
            'project': forms.Select(attrs={
                'class': 'w-full rounded-2xl border border-violet-500/20 bg-slate-950 px-4 py-3 text-slate-100 outline-none transition focus:border-violet-500 focus:ring-2 focus:ring-violet-500/30',
            }),
        }

class TaskCategoryForm(forms.ModelForm):
    class Meta:
        model = TaskCategory
        fields = ['name']

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'project_number', 'start_date', 'end_date', 'project_hours']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['category', 'project', 'name']