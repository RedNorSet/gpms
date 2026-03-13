from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import User


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Username',
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Password',
    }))


class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control', 'placeholder': 'Password'
    }))
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control', 'placeholder': 'Confirm Password'
    }))

    class Meta:
        model  = User
        fields = ['username', 'full_name', 'email', 'student_id', 'department']
        widgets = {
            'username':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'full_name':  forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'email':      forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'student_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Student ID'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Department'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        user.role = 'student'
        if commit:
            user.save()
        return user


class CreateUserForm(forms.ModelForm):
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control', 'placeholder': 'Password'
    }))
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control', 'placeholder': 'Confirm Password'
    }))
    role = forms.ChoiceField(
        choices=[('supervisor', 'Supervisor'), ('coordinator', 'Coordinator')],
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model  = User
        fields = ['username', 'full_name', 'email', 'department', 'role']
        widgets = {
            'username':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'full_name':  forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'email':      forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Department'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            if user.role == 'supervisor':
                from .models import SupervisorProfile
                SupervisorProfile.objects.get_or_create(user=user)
        return user


class EditUserForm(forms.ModelForm):
    new_password = forms.CharField(
        label='New Password', required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 'placeholder': 'Leave blank to keep current password'
        })
    )
    role = forms.ChoiceField(
        choices=[('student', 'Student'), ('supervisor', 'Supervisor')],
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model  = User
        fields = ['username', 'full_name', 'email', 'department', 'role']
        widgets = {
            'username':   forms.TextInput(attrs={'class': 'form-control'}),
            'full_name':  forms.TextInput(attrs={'class': 'form-control'}),
            'email':      forms.EmailInput(attrs={'class': 'form-control'}),
            'department': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        new_password = self.cleaned_data.get('new_password')
        if new_password:
            user.set_password(new_password)
        if commit:
            user.save()
            if user.role == 'supervisor':
                from .models import SupervisorProfile
                SupervisorProfile.objects.get_or_create(user=user)
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model  = User
        fields = ['full_name', 'email', 'department', 'avatar']
        widgets = {
            'full_name':  forms.TextInput(attrs={'class': 'form-control'}),
            'email':      forms.EmailInput(attrs={'class': 'form-control'}),
            'department': forms.TextInput(attrs={'class': 'form-control'}),
            'avatar':     forms.FileInput(attrs={'class': 'form-control'}),
        }
