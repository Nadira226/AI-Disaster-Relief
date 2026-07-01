from django.contrib import admin
from .models import Resource, ResourceLog


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = [
        'resource_type', 'quantity', 'unit',
        'location', 'minimum_stock', 'last_updated'
    ]
    list_filter = ['resource_type']
    search_fields = ['location']


@admin.register(ResourceLog)
class ResourceLogAdmin(admin.ModelAdmin):
    list_display = [
        'resource', 'action',
        'quantity_changed', 'updated_by', 'timestamp'
    ]
    list_filter = ['action']