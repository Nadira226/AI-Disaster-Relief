from django.shortcuts import render
from volunteers.models import Volunteer
from tasks.models import Task, DisasterReport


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

    recent_volunteers = Volunteer.objects.order_by(
        '-registered_at'
    )[:5]

    # Skill wise volunteer count
    skill_counts = {}
    for skill_code, skill_name in Volunteer.SKILL_CHOICES:
        count = Volunteer.objects.filter(skill=skill_code).count()
        skill_counts[skill_name] = count

    context = {
        # Volunteer stats
        'total_volunteers': total_volunteers,
        'available_volunteers': available_volunteers,
        'assigned_volunteers': assigned_volunteers,

        # Disaster stats
        'active_disasters': active_disasters,

        # Task stats
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'inprogress_tasks': inprogress_tasks,
        'completed_tasks': completed_tasks,

        # Recent data
        'recent_disasters': recent_disasters,
        'recent_tasks': recent_tasks,
        'recent_volunteers': recent_volunteers,
        'skill_counts': skill_counts,
    }

    return render(request, 'dashboard/admin_dashboard.html', context)