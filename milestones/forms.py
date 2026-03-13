from django import forms
from .models import Milestone, Deliverable, Feedback


class MilestoneForm(forms.ModelForm):
    class Meta:
        model  = Milestone
        fields = ['title', 'description', 'due_date', 'weight']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Milestone title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'What should be delivered?'
            }),
            'due_date': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date'
            }),
            'weight': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'max': 100
            }),
        }


class DeliverableForm(forms.ModelForm):
    class Meta:
        model  = Deliverable
        fields = ['file', 'notes']
        widgets = {
            'file':  forms.FileInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 2,
                'placeholder': 'Any notes about this submission...'
            }),
        }


class FeedbackForm(forms.ModelForm):
    class Meta:
        model  = Feedback
        fields = ['comment', 'score']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': 'Write your feedback here...'
            }),
            'score': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0, 'max': 100,
                'placeholder': 'Score out of 100 (optional)'
            }),
        }
