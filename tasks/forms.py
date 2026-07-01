from django import forms
from .models import DisasterReport, Task


class DisasterReportForm(forms.ModelForm):
    class Meta:
        model = DisasterReport
        fields = [
            'disaster_type', 'location',
            'latitude', 'longitude',
            'description', 'severity', 'reported_by'
        ]
        widgets = {
            'disaster_type': forms.Select(attrs={'class': 'form-select'}),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Disaster area location'
            }),
            'latitude': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: 11.0168',
                'step': 'any'
            }),
            'longitude': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: 76.9558',
                'step': 'any'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Disaster details'
            }),
            'severity': forms.Select(attrs={'class': 'form-select'}),
            'reported_by': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your name'
            }),
        }


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['disaster', 'task_type', 'reporting_time']
        widgets = {
            'disaster': forms.Select(attrs={'class': 'form-select'}),
            'task_type': forms.Select(attrs={'class': 'form-select'}),
            'reporting_time': forms.DateTimeInput(
                attrs={
                    'class': 'form-control',
                    'type': 'datetime-local'
                },
                format='%Y-%m-%dT%H:%M'
            ),
        }
        labels = {
            'disaster': 'Select Disaster',
            'task_type': 'Task Type',
            'reporting_time': 'Reporting Time',
        }