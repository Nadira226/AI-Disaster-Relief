from django.contrib import admin
from .models import DisasterReport

@admin.register(DisasterReport)
class DisasterReportAdmin(admin.ModelAdmin):
    list_display = [
        'disaster_type', 'location', 
        'severity', 'is_active', 'reported_at'
    ]
    list_filter = ['disaster_type', 'severity', 'is_active']
    search_fields = ['location', 'description']
