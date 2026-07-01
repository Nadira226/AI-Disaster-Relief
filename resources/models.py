from django.db import models

class Resource(models.Model):
    RESOURCE_TYPES = [
        ('food', '🍱 Food Packets'),
        ('water', '💧 Drinking Water'),
        ('medicine', '💊 Medicines'),
        ('blanket', '🛏️ Blankets'),
        ('clothing', '👕 Clothing'),
        ('firstaid', '🩹 First Aid Kits'),
    ]

    UNIT_CHOICES = [
        ('packets', 'Packets'),
        ('liters', 'Liters'),
        ('boxes', 'Boxes'),
        ('units', 'Units'),
        ('kgs', 'Kgs'),
    ]

    resource_type = models.CharField(
        max_length=20, choices=RESOURCE_TYPES
    )
    quantity = models.IntegerField(default=0)
    unit = models.CharField(
        max_length=20, choices=UNIT_CHOICES, default='units'
    )
    location = models.CharField(max_length=200)
    minimum_stock = models.IntegerField(
        default=10,
        help_text="Below this quantity — LOW STOCK"
    )
    last_updated = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.get_resource_type_display()} - {self.location}"

    @property
    def is_low_stock(self):
        return self.quantity <= self.minimum_stock

    @property
    def stock_status(self):
        if self.quantity == 0:
            return 'out'
        elif self.quantity <= self.minimum_stock:
            return 'low'
        else:
            return 'ok'

    class Meta:
        ordering = ['resource_type']

class ResourceLog(models.Model):
    """
    We maintain a log whenever resources are added or removed.
    """
    ACTION_CHOICES = [
        ('add', 'Stock Added'),
        ('remove', 'Stock Removed'),
        ('distribute', 'Distributed'),
    ]

    resource = models.ForeignKey(
        Resource, on_delete=models.CASCADE,
        related_name='logs'
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    quantity_changed = models.IntegerField()
    reason = models.CharField(max_length=200, blank=True)
    updated_by = models.CharField(max_length=100, default='Admin')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.resource} - {self.action} - {self.quantity_changed}"

    class Meta:
        ordering = ['-timestamp']

        