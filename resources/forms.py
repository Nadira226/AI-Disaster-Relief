from django import forms
from .models import Resource, ResourceLog


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = [
            'resource_type', 'quantity',
            'unit', 'location',
            'minimum_stock', 'notes'
        ]
        widgets = {
            'resource_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'unit': forms.Select(attrs={
                'class': 'form-select'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Relief center location'
            }),
            'minimum_stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Additional notes...'
            }),
        }


class UpdateStockForm(forms.Form):
    ACTION_CHOICES = [
        ('add', '➕ Add Stock'),
        ('remove', '➖ Remove Stock'),
        ('distribute', '📦 Mark as Distributed'),
    ]

    action = forms.ChoiceField(
        choices=ACTION_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    quantity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Quantity'
        })
    )
    reason = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Reason (optional)'
        })
    )
    updated_by = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your name'
        })
    )

    