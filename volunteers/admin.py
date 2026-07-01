from django.contrib import admin
from .models import *

@admin.register(Volunteer)
class VolunteerAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_number', 'location', 
                    'skill', 'status', 'registered_at']
    list_filter = ['skill', 'status']
    search_fields = ['name', 'contact_number', 'location']
    

