from django import forms
from .models import Team


class TeamForm(forms.ModelForm):
    class Meta:
        model  = Team
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter team name',
            })
        }


class InviteMemberForm(forms.Form):
    student_id = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter student ID',
        })
    )
