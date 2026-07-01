from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import DisasterReport, Task
from .forms import DisasterReportForm, TaskForm
from volunteers.ai_matching import find_best_volunteer
from volunteers.sms_service import send_task_sms
from django.contrib.auth.decorators import login_required
from .models import DisasterReport, Task, TaskResourceUsage


def report_disaster(request):
    if request.method == 'POST':
        form = DisasterReportForm(request.POST)
        if form.is_valid():
            report = form.save()
            messages.success(
                request,
                f"🆘 Report submitted! #{report.id} - {report.location}"
            )
            return redirect('disaster_list')
        else:
            messages.error(request, "❌ Error! Check form again.")
    else:
        form = DisasterReportForm()
    return render(request, 'tasks/report_disaster.html', {'form': form})


def disaster_list(request):
    active_disasters = DisasterReport.objects.filter(is_active=True)
    past_disasters = DisasterReport.objects.filter(is_active=False)
    context = {
        'active_disasters': active_disasters,
        'past_disasters': past_disasters,
    }
    return render(request, 'tasks/disaster_list.html', context)


def disaster_detail(request, pk):
    disaster = get_object_or_404(DisasterReport, pk=pk)
    ai_volunteer = None
    ai_reason = None
    ai_arrival = None

    if request.method == 'POST' and 'find_volunteer' in request.POST:
        ai_volunteer, ai_reason, ai_arrival = find_best_volunteer(disaster)
        if ai_volunteer:
            messages.success(
                request, f"✅ AI selected: {ai_volunteer.name}"
            )
        else:
            messages.error(request, f"❌ {ai_reason}")

    context = {
        'disaster': disaster,
        'ai_volunteer': ai_volunteer,
        'ai_reason': ai_reason,
        'ai_arrival': ai_arrival,
    }
    return render(request, 'tasks/disaster_detail.html', context)


def create_task(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            disaster = task.disaster

            # AI — Find the best volunteer
            best_volunteer, reason, arrival = find_best_volunteer(disaster)

            if best_volunteer:
                task.assigned_volunteer = best_volunteer
                task.ai_matching_reason = reason
                task.save()

                # update the volunteer status
                best_volunteer.status = 'assigned'
                best_volunteer.save()

                # send email notification
                email_sent, email_result = send_task_sms(best_volunteer, task)
                task.sms_sent = email_sent
                task.save()

                msg = f"✅ Task assigned to {best_volunteer.name}!"
                if email_sent:
                    msg += " 📧 Email sent!"
                else:
                    msg += f" ⚠️ Email failed: {email_result}"
                messages.success(request, msg)

            else:
                task.save()
                messages.warning(
                    request,
                    "⚠️ Task created but no volunteer found."
                )

            return redirect('task_detail', pk=task.pk)
    else:
        form = TaskForm()

    return render(request, 'tasks/create_task.html', {'form': form})


def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    return render(request, 'tasks/task_detail.html', {'task': task})


def task_list(request):
    tasks = Task.objects.select_related(
        'disaster', 'assigned_volunteer'
    ).all()
    return render(request, 'tasks/task_list.html', {'tasks': tasks})


@login_required(login_url='/volunteers/login/')
def update_task_status(request, pk):
    """Volunteers can update the status of their own tasks."""
    from volunteers.models import Volunteer

    task = get_object_or_404(Task, pk=pk)

    try:
        volunteer = Volunteer.objects.get(user=request.user)
    except Volunteer.DoesNotExist:
        messages.error(request, "❌ Volunteer profile not found!")
        return redirect('volunteer_dashboard')

    if task.assigned_volunteer != volunteer:
        messages.error(request, "❌ This is not your task!")
        return redirect('volunteer_dashboard')

    if request.method == 'POST':
        new_status = request.POST.get('status')

        if new_status in ['in_progress', 'completed']:
            task.status = new_status
            task.save()

            if new_status == 'completed':
                volunteer.status = 'available'
                volunteer.save()

            messages.success(
                request,
                f"✅ Task status updated to {task.get_status_display()}!"
            )

        return redirect('volunteer_dashboard')

    return redirect('volunteer_dashboard')


@login_required(login_url='/volunteers/login/')
def use_resources(request, pk):
    """Volunteers can update the quantity of resources used for a task."""
    from volunteers.models import Volunteer
    from resources.models import Resource, ResourceLog

    task = get_object_or_404(Task, pk=pk)

    try:
        volunteer = Volunteer.objects.get(user=request.user)
    except Volunteer.DoesNotExist:
        messages.error(request, "❌ Volunteer profile not found!")
        return redirect('volunteer_dashboard')

    if task.assigned_volunteer != volunteer:
        messages.error(request, "❌ This is not your task!")
        return redirect('volunteer_dashboard')

    if request.method == 'POST':
        # Multiple resources oru saatham update pannalam
        for key, value in request.POST.items():
            if key.startswith('resource_') and value:
                try:
                    resource_id = int(key.replace('resource_', ''))
                    qty_used = int(value)

                    if qty_used > 0:
                        resource = Resource.objects.get(id=resource_id)

                        if qty_used > resource.quantity:
                            messages.error(
                                request,
                                f"❌Only {resource.get_resource_type_display()} "
                                f"of {resource.quantity} {resource.unit} are available!"
                            )
                            continue

                        # reduce the stock
                        resource.quantity -= qty_used
                        resource.save()

                        # track thr usage
                        TaskResourceUsage.objects.create(
                            task=task,
                            resource=resource,
                            quantity_used=qty_used
                        )

                        # create log
                        ResourceLog.objects.create(
                            resource=resource,
                            action='distribute',
                            quantity_changed=qty_used,
                            reason=f"Used in task: {task.get_task_type_display()} - {task.disaster.location}",
                            updated_by=volunteer.name
                        )

                except (ValueError, Resource.DoesNotExist):
                    continue

        messages.success(request, "✅ Resources updated successfully!")
        return redirect('volunteer_dashboard')

    # GET request — show the resources list
    resources = Resource.objects.all()
    context = {
        'task': task,
        'resources': resources,
    }
    return render(request, 'tasks/use_resources.html', context)