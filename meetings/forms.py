from django import forms
from .models import Meeting


class MeetingForm(forms.ModelForm):
    class Meta:
        model  = Meeting
        fields = ['title', 'datetime', 'location', 'meeting_type', 'notes']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Meeting title'
            }),
            'datetime': forms.DateTimeInput(attrs={
                'class': 'form-control', 'type': 'datetime-local'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. Room B204 or Online'
            }),
            'meeting_type': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Optional agenda or notes...'
            }),
        }
