from django.shortcuts import render
from volunteers.models import Volunteer
from tasks.models import Task, DisasterReport
import json
from django.contrib.auth.decorators import login_required, user_passes_test

def admin_only(user):
    return user.is_staff

@login_required(login_url='/volunteers/login/')
@user_passes_test(admin_only, login_url='/volunteers/login/')
def admin_dashboard(request):
    # Statistics
    total_volunteers = Volunteer.objects.count()
    available_volunteers = Volunteer.objects.filter(
        status='available'
    ).count()
    assigned_volunteers = Volunteer.objects.filter(
        status='assigned'
    ).count()
    active_disasters = DisasterReport.objects.filter(
        is_active=True
    ).count()
    total_tasks = Task.objects.count()
    pending_tasks = Task.objects.filter(status='pending').count()
    inprogress_tasks = Task.objects.filter(status='in_progress').count()
    completed_tasks = Task.objects.filter(status='completed').count()

    # Recent data
    recent_disasters = DisasterReport.objects.filter(
        is_active=True
    ).order_by('-reported_at')[:5]

    recent_tasks = Task.objects.select_related(
        'disaster', 'assigned_volunteer'
    ).order_by('-created_at')[:5]

    recent_volunteers = Volunteer.objects.order_by('-registered_at')[:5]

    # Skill wise count
    skill_counts = {}
    for skill_code, skill_name in Volunteer.SKILL_CHOICES:
        count = Volunteer.objects.filter(skill=skill_code).count()
        skill_counts[skill_name] = count

    # Map data — JSON format
    volunteers_json = json.dumps([
        {
            'name': v.name,
            'skill': v.get_skill_display(),
            'status': v.status,
            'status_display': v.get_status_display(),
            'location': v.location,
            'lat': float(v.latitude) if v.latitude else None,
            'lon': float(v.longitude) if v.longitude else None,
        }
        for v in Volunteer.objects.all()
        if v.latitude and v.longitude
    ])

    disasters_json = json.dumps([
        {
            'type': d.get_disaster_type_display(),
            'location': d.location,
            'severity': d.severity,
            'severity_display': d.get_severity_display(),
            'description': d.description,
            'lat': float(d.latitude),
            'lon': float(d.longitude),
        }
        for d in DisasterReport.objects.filter(is_active=True)
        if d.latitude and d.longitude
    ])

    context = {
        'total_volunteers': total_volunteers,
        'available_volunteers': available_volunteers,
        'assigned_volunteers': assigned_volunteers,
        'active_disasters': active_disasters,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'inprogress_tasks': inprogress_tasks,
        'completed_tasks': completed_tasks,
        'recent_disasters': recent_disasters,
        'recent_tasks': recent_tasks,
        'recent_volunteers': recent_volunteers,
        'skill_counts': skill_counts,
        'volunteers_json': volunteers_json,
        'disasters_json': disasters_json,
    }

    return render(request, 'dashboard/admin_dashboard.html', context)