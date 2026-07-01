from django.db import models
from volunteers.models import Volunteer


class DisasterReport(models.Model):
    DISASTER_TYPES = [
        ('flood', '🌊 Flood'),
        ('fire', '🔥 Fire'),
        ('earthquake', '🌍 Earthquake'),
        ('accident', '🚗 Accident'),
        ('cyclone', '🌀 Cyclone'),
    ]

    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    disaster_type = models.CharField(max_length=20, choices=DISASTER_TYPES)
    location = models.CharField(max_length=200)
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6,
        null=True, blank=True
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6,
        null=True, blank=True
    )
    description = models.TextField()
    severity = models.CharField(
        max_length=10,
        choices=SEVERITY_CHOICES,
        default='medium'
    )
    reported_by = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    reported_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_disaster_type_display()} - {self.location}"

    class Meta:
        ordering = ['-reported_at']


class Task(models.Model):
    TASK_TYPES = [
        ('food_dist', 'Food Distribution'),
        ('medical', 'Medical Camp Support'),
        ('rescue', 'Rescue Assistance'),
        ('water', 'Water Supply Distribution'),
        ('general', 'General Support'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    disaster = models.ForeignKey(
        DisasterReport, on_delete=models.CASCADE
    )
    task_type = models.CharField(max_length=20, choices=TASK_TYPES)
    assigned_volunteer = models.ForeignKey(
        Volunteer,
        on_delete=models.SET_NULL,
        null=True, blank=True
    )
    reporting_time = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    ai_matching_reason = models.TextField(blank=True)
    sms_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_task_type_display()} - {self.status}"

    class Meta:
        ordering = ['-created_at']

class TaskResourceUsage(models.Model):
    """Track the quantity of resources used for the task"""
    task = models.ForeignKey(
        Task, on_delete=models.CASCADE,
        related_name='resource_usages'
    )
    resource = models.ForeignKey(
        'resources.Resource', on_delete=models.CASCADE
    )
    quantity_used = models.IntegerField(default=0)
    used_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.task} - {self.resource} - {self.quantity_used}"

