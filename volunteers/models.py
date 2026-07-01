from django.db import models
from django.contrib.auth.models import User


class Volunteer(models.Model):
    SKILL_CHOICES = [
        ('first_aid', 'First Aid'),
        ('medical', 'Medical Support'),
        ('food', 'Food Distribution'),
        ('rescue', 'Rescue Operations'),
        ('transport', 'Transportation'),
        ('general', 'General Volunteer'),
    ]

    STATUS_CHOICES = [
        ('available', 'Available'),
        ('assigned', 'Assigned'),
        ('busy', 'Busy'),
    ]

    # Django User link pannurom
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True, blank=True
    )
    name = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=15, unique=True)
    email = models.EmailField(unique=True, null=True, blank=True)
    location = models.CharField(max_length=200)
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6,
        null=True, blank=True
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6,
        null=True, blank=True
    )
    skill = models.CharField(max_length=20, choices=SKILL_CHOICES)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='available'
    )
    registered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.get_skill_display()}"