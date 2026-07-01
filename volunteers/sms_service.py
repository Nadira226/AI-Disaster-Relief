from django.core.mail import send_mail
from django.conf import settings


def send_task_email(volunteer_email, volunteer_name, task):
    """
    A task assignment email will be sent to all volunteers.
    """
    task_display = dict(task.TASK_TYPES).get(
        task.task_type, task.task_type
    )
    time_str = task.reporting_time.strftime("%I:%M %p")
    date_str = task.reporting_time.strftime("%d-%m-%Y")

    subject = f"🆘 Emergency Task Assigned - {task.disaster.location}"

    message = f"""Dear {volunteer_name},

You have been assigned an emergency relief task.

TASK DETAILS:
━━━━━━━━━━━━━━━━━━━━━
Task Type    : {task_display}
Location     : {task.disaster.location}
Disaster     : {task.disaster.get_disaster_type_display()}
Severity     : {task.disaster.get_severity_display()}
Reporting    : {time_str} on {date_str}
━━━━━━━━━━━━━━━━━━━━━

Please reach the location on time.
Stay safe and thank you for volunteering!

- Disaster Relief Team
"""

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[volunteer_email],
            fail_silently=False,
        )
        return True, "Email sent successfully"

    except Exception as e:
        return False, str(e)


# SMS function also keep pannuvom (future use)
def send_task_sms(volunteer, task):
    """
    If volunteers have an email address, we will send them an email.
    """
    if hasattr(volunteer, 'email') and volunteer.email:
        return send_task_email(volunteer.email, volunteer.name, task)
    return False, "No email address found"