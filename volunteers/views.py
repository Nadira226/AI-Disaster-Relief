from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Volunteer
from .forms import VolunteerRegistrationForm, LoginForm


def register_volunteer(request):
    """Register a volunteer and create a Django user account"""
    if request.user.is_authenticated:
        return redirect('volunteer_dashboard')

    if request.method == 'POST':
        form = VolunteerRegistrationForm(request.POST)
        print(form)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
                email=form.cleaned_data.get('email', '')
            )
            print(user)

            volunteer = form.save(commit=False)
            volunteer.user = user
            volunteer.save()

            login(request, user)

            messages.success(
                request,
                f"✅ Welcome {volunteer.name}! Registration successful!"
            )
            return redirect('volunteer_dashboard')
        else:
            messages.error(request, "❌ Error! Check the form.")
    else:
        form = VolunteerRegistrationForm()

    return render(request, 'volunteers/register.html', {'form': form})


def login_view(request):
    """Login page"""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        return redirect('volunteer_dashboard')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"✅ Welcome back!")

            
            if user.is_staff:
                return redirect('admin_dashboard')
            return redirect('volunteer_dashboard')
        else:
            messages.error(request, "❌ Invalid username or password!")
    else:
        form = LoginForm()

    return render(request, 'volunteers/login.html', {'form': form})


def logout_view(request):
    """Logout"""
    logout(request)
    messages.success(request, "✅ Logged out successfully!")
    return redirect('login')


@login_required(login_url='login')
def volunteer_dashboard(request):
    """Volunteer's own dashboard"""
    try:
        volunteer = Volunteer.objects.get(user=request.user)
    except Volunteer.DoesNotExist:
        volunteer = None

    from tasks.models import Task, DisasterReport

    active_disasters = DisasterReport.objects.filter(
        is_active=True
    ).order_by('-reported_at')[:5]

    
    my_tasks = Task.objects.filter(
        assigned_volunteer=volunteer
    ).order_by('-created_at') if volunteer else []

    context = {
        'volunteer': volunteer,
        'active_disasters': active_disasters,
        'my_tasks': my_tasks,
    }
    return render(
        request, 'volunteers/volunteer_dashboard.html', context
    )


@login_required(login_url='login')
def volunteer_list(request):
    """Admin only — all volunteers full details"""
    if not request.user.is_staff:
        messages.error(request, "❌ Admin access only!")
        return redirect('volunteer_dashboard')

    volunteers = Volunteer.objects.all().order_by('-registered_at')
    
    # Stats
    total = volunteers.count()
    available_count = volunteers.filter(status='available').count()
    assigned_count = volunteers.filter(status='assigned').count()
    busy_count = volunteers.filter(status='busy').count()

    context = {
        'volunteers': volunteers,
        'total': total,
        'available_count': available_count,
        'assigned_count': assigned_count,
        'busy_count': busy_count,
    }
    return render(request, 'volunteers/list.html', context)


@login_required(login_url='login')
def delete_volunteer(request, pk):
    """Admin only — volunteer delete"""
    if not request.user.is_staff:
        messages.error(request, "❌ Admin access only!")
        return redirect('volunteer_dashboard')

    volunteer = Volunteer.objects.get(pk=pk)
    name = volunteer.name
    
    # Linked user account um delete pannurom
    if volunteer.user:
        volunteer.user.delete()
    volunteer.delete()
    
    messages.success(request, f"✅ {name} removed successfully!")
    return redirect('volunteer_list')


@login_required(login_url='login')
def change_volunteer_status(request, pk):
    """Admin only — manually status change"""
    if not request.user.is_staff:
        messages.error(request, "❌ Admin access only!")
        return redirect('volunteer_dashboard')

    if request.method == 'POST':
        volunteer = Volunteer.objects.get(pk=pk)
        new_status = request.POST.get('status')
        if new_status in ['available', 'assigned', 'busy']:
            volunteer.status = new_status
            volunteer.save()
            messages.success(
                request,
                f"✅ {volunteer.name} status updated to {volunteer.get_status_display()}!"
            )
    return redirect('volunteer_list')

@login_required(login_url='/volunteers/login/')
def chatbot_view(request):
    """DisasterCare AI Chatbot"""
    response = None
    user_question = None
    disaster = None

    # Active disasters list — dropdown ku
    from tasks.models import DisasterReport
    active_disasters = DisasterReport.objects.filter(is_active=True)

    if request.method == 'POST':
        user_question = request.POST.get('question', '').strip()
        disaster = request.POST.get('disaster', '').strip()

        if user_question:
            from .ai_chatbot import disaster_chatbot
            response = disaster_chatbot(user_question, disaster)

    context = {
        'response': response,
        'user_question': user_question,
        'disaster': disaster,
        'active_disasters': active_disasters,
    }
    return render(request, 'volunteers/chatbot.html', context)
