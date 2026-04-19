from django.conf import settings
from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="%(class)s_created",)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_by = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="%(class)s_updated",)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class TaskCategory(TimeStampedModel):
    owner = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="task_categories",)
    name = models.CharField(max_length=120)

    def __str__(self):
        return self.name


class Project(TimeStampedModel):
    owner = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="projects",)
    name = models.CharField(max_length=120)
    project_number = models.CharField(max_length=50, unique=True, blank=True, null=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    project_hours = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return self.name


class Task(TimeStampedModel):
    owner = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tasks",)
    category = models.ForeignKey( TaskCategory, on_delete=models.CASCADE, related_name="tasks",)
    project = models.ForeignKey( Project, on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks",)
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class TimeEntry(TimeStampedModel):
    owner               = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="time_entries",)
    category            = models.ForeignKey( TaskCategory, on_delete=models.CASCADE, related_name="time_entries",)
    tasks               = models.ManyToManyField(Task, related_name="time_entries")
    project             = models.ForeignKey( Project, on_delete=models.SET_NULL, null=True, blank=True, related_name="time_entries",)
    
    # Actual work time
    start_time          = models.DateTimeField()
    end_time            = models.DateTimeField()

    # Planned / scheduled time
    scheduled_start_time = models.DateTimeField(null=True, blank=True)
    scheduled_end_time   = models.DateTimeField(null=True, blank=True)

    # Recurring flag
    is_recurring        = models.BooleanField(default=False)

    notes               = models.TextField(blank=True)

    def __str__(self):
        return f"{self.owner} | {self.start_time} → {self.end_time}"