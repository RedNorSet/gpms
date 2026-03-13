from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User, SupervisorProfile
from .forms import LoginForm, RegisterForm, ProfileForm, CreateUserForm, EditUserForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm(request)
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def user_list_view(request):
    if not request.user.is_coordinator():
        return redirect('dashboard')
    users = User.objects.all().order_by('role', 'full_name')
    return render(request, 'accounts/user_list.html', {'users': users})


@login_required
def create_user_view(request):
    if not request.user.is_coordinator():
        return redirect('dashboard')
    if request.method == 'POST':
        form = CreateUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Account created for {user.full_name} ({user.role}).')
            return redirect('user_list')
    else:
        form = CreateUserForm()
    return render(request, 'accounts/create_user.html', {'form': form})


@login_required
def edit_user_view(request, pk):
    if not request.user.is_coordinator():
        return redirect('dashboard')
    target = get_object_or_404(User, pk=pk)
    if target.role == 'coordinator':
        messages.error(request, 'You cannot edit another coordinator.')
        return redirect('user_list')
    if request.method == 'POST':
        form = EditUserForm(request.POST, instance=target)
        if form.is_valid():
            form.save()
            messages.success(request, f'{target.full_name} updated successfully.')
            return redirect('user_list')
    else:
        form = EditUserForm(instance=target)
    return render(request, 'accounts/edit_user.html', {'form': form, 'target': target})


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def supervisor_list_view(request):
    supervisors = User.objects.filter(role='supervisor').select_related(
        'supervisor_profile'
    ).order_by('full_name')
    return render(request, 'accounts/supervisor_list.html', {'supervisors': supervisors})


@login_required
def supervisor_profile_view(request, pk):
    supervisor = get_object_or_404(User, pk=pk, role='supervisor')
    # check if this student's team already sent a request to this supervisor
    existing_request = None
    membership = None
    if request.user.is_student():
        membership = request.user.team_memberships.select_related('team').first()
        if membership:
            from projects.models import SupervisionRequest
            existing_request = SupervisionRequest.objects.filter(
                team=membership.team, supervisor=supervisor
            ).first()
    return render(request, 'accounts/supervisor_profile.html', {
        'supervisor':        supervisor,
        'membership':        membership,
        'existing_request':  existing_request,
    })
