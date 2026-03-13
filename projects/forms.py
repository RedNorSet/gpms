from django import forms
from .models import Project


class ProjectProposalForm(forms.ModelForm):
    class Meta:
        model  = Project
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Project title',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Describe your project idea, goals, and expected outcomes...',
            }),
        }


class RejectProjectForm(forms.Form):
    reason = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Explain why the proposal is being rejected...',
        })
    )
