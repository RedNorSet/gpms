from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from accounts.models import User
from teams.models import TeamMember
from notifications.utils import notify, notify_many
from .models import Project, SupervisionRequest
from .forms import ProjectProposalForm, RejectProjectForm


@login_required
def submit_proposal_view(request):
    if not request.user.is_student():
        return redirect('dashboard')

    # must be a team leader
    membership = TeamMember.objects.filter(user=request.user, role='leader').first()
    if not membership:
        messages.error(request, 'Only a team leader can submit a proposal.')
        return redirect('dashboard')

    team = membership.team

    # already has a project
    if hasattr(team, 'project'):
        return redirect('project_detail', pk=team.project.pk)

    if request.method == 'POST':
        form = ProjectProposalForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.team         = team
            project.status       = 'submitted'
            project.submitted_at = timezone.now()
            project.save()
            messages.success(request, 'Proposal submitted! Waiting for coordinator approval.')
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectProposalForm()

    return render(request, 'projects/submit.html', {'form': form, 'team': team})


@login_required
def project_detail_view(request, pk):
    project = get_object_or_404(Project, pk=pk)

    # access control
    if request.user.is_student():
        if not project.team.memberships.filter(user=request.user).exists():
            messages.error(request, 'Access denied.')
            return redirect('dashboard')
    elif request.user.is_supervisor():
        if project.supervisor != request.user:
            messages.error(request, 'Access denied.')
            return redirect('dashboard')

    reject_form = RejectProjectForm()
    return render(request, 'projects/detail.html', {
        'project':     project,
        'reject_form': reject_form,
    })


@login_required
def project_list_view(request):
    if request.user.is_coordinator():
        projects = Project.objects.select_related('team', 'supervisor').all().order_by('-created_at')
    elif request.user.is_supervisor():
        projects = Project.objects.filter(supervisor=request.user).order_by('-created_at')
    else:
        return redirect('dashboard')
    return render(request, 'projects/list.html', {'projects': projects})


@login_required
def approve_project_view(request, pk):
    if not request.user.is_coordinator():
        return redirect('dashboard')

    project = get_object_or_404(Project, pk=pk)

    if request.method == 'POST':
        action = request.POST.get('action')
        team_users = [m.user for m in project.team.memberships.select_related('user')]
        if action == 'approve':
            project.status      = 'approved'
            project.approved_at = timezone.now()
            project.approved_by = request.user
            project.save()
            notify_many(
                team_users,
                'approval',
                f'Project Approved: {project.title}',
                f'Your project "{project.title}" has been approved by the coordinator.',
                f'/projects/{project.pk}/',
            )
            messages.success(request, f'"{project.title}" has been approved.')
        elif action == 'reject':
            form = RejectProjectForm(request.POST)
            if form.is_valid():
                project.status           = 'rejected'
                project.rejection_reason = form.cleaned_data['reason']
                project.save()
                notify_many(
                    team_users,
                    'approval',
                    f'Project Rejected: {project.title}',
                    f'Your project "{project.title}" was rejected. Reason: {project.rejection_reason}',
                    f'/projects/{project.pk}/',
                )
                messages.warning(request, f'"{project.title}" has been rejected.')

    return redirect('project_detail', pk=pk)


@login_required
def assign_supervisor_view(request, pk):
    if not request.user.is_coordinator():
        return redirect('dashboard')

    project = get_object_or_404(Project, pk=pk)

    if request.method == 'POST':
        supervisor_id = request.POST.get('supervisor_id')
        supervisor = get_object_or_404(User, pk=supervisor_id, role='supervisor')
        project.supervisor = supervisor
        project.status     = 'active'
        project.save()
        # notify the supervisor
        notify(
            supervisor,
            'approval',
            f'Project Assigned: {project.title}',
            f'You have been assigned as supervisor for "{project.title}" ({project.team.name}).',
            f'/projects/{project.pk}/',
        )
        # notify team members
        team_users = [m.user for m in project.team.memberships.select_related('user')]
        notify_many(
            team_users,
            'approval',
            f'Supervisor Assigned: {project.title}',
            f'{supervisor.full_name} has been assigned as your supervisor.',
            f'/projects/{project.pk}/',
        )
        messages.success(request, f'{supervisor.full_name} assigned as supervisor.')
        return redirect('project_detail', pk=pk)

    supervisors = User.objects.filter(role='supervisor').order_by('full_name')
    return render(request, 'projects/assign.html', {
        'project':     project,
        'supervisors': supervisors,
    })


@login_required
def send_supervision_request_view(request, supervisor_pk):
    """Student team sends a pitch to a supervisor."""
    if not request.user.is_student():
        return redirect('dashboard')

    from teams.models import TeamMember
    membership = TeamMember.objects.filter(user=request.user, role='leader').first()
    if not membership:
        messages.error(request, 'Only the team leader can send supervision requests.')
        return redirect('supervisor_list')

    team = membership.team
    supervisor = get_object_or_404(User, pk=supervisor_pk, role='supervisor')

    if SupervisionRequest.objects.filter(team=team, supervisor=supervisor).exists():
        messages.warning(request, 'You already sent a request to this supervisor.')
        return redirect('supervisor_profile', pk=supervisor_pk)

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        pitch = request.POST.get('pitch', '').strip()
        if not title or not pitch:
            messages.error(request, 'Please fill in both the project title and your pitch.')
            return redirect('supervisor_profile', pk=supervisor_pk)

        SupervisionRequest.objects.create(
            team=team, supervisor=supervisor, title=title, pitch=pitch
        )
        notify(
            supervisor,
            'approval',
            f'Supervision Request from {team.name}',
            f'Team "{team.name}" wants you to supervise their project: "{title}".',
            f'/auth/supervisors/{supervisor.pk}/',
        )
        messages.success(request, f'Request sent to {supervisor.full_name}!')
        return redirect('supervisor_profile', pk=supervisor_pk)

    return redirect('supervisor_profile', pk=supervisor_pk)


@login_required
def supervision_requests_view(request):
    """Supervisor sees incoming requests and can accept/decline."""
    if not request.user.is_supervisor():
        return redirect('dashboard')

    if request.method == 'POST':
        req_pk = request.POST.get('request_pk')
        action = request.POST.get('action')
        req = get_object_or_404(SupervisionRequest, pk=req_pk, supervisor=request.user)

        team_users = [m.user for m in req.team.memberships.select_related('user')]
        if action == 'accept':
            req.status = 'accepted'
            req.save()

            # auto-assign supervisor to the team's project if one exists
            project = getattr(req.team, 'project', None)
            if project and project.supervisor is None:
                project.supervisor = request.user
                if project.status == 'approved':
                    project.status = 'active'
                project.save()
                notify_many(
                    team_users,
                    'approval',
                    f'Supervisor Assigned: {project.title}',
                    f'{request.user} accepted your request and is now your supervisor for "{project.title}".',
                    f'/projects/{project.pk}/',
                )
            else:
                notify_many(
                    team_users,
                    'approval',
                    f'Supervision Request Accepted',
                    f'{request.user} accepted your supervision request for "{req.title}". '
                    f'The coordinator will finalise the assignment once your proposal is approved.',
                    f'/auth/supervisors/{request.user.pk}/',
                )
            messages.success(request, f'Accepted request from {req.team.name}.')
        elif action == 'decline':
            req.status = 'declined'
            req.save()
            notify_many(
                team_users,
                'approval',
                f'Supervision Request Declined',
                f'{request.user} declined your supervision request for "{req.title}".',
                f'/auth/supervisors/{request.user.pk}/',
            )
            messages.warning(request, f'Declined request from {req.team.name}.')
        return redirect('supervision_requests')

    requests_qs = SupervisionRequest.objects.filter(
        supervisor=request.user
    ).select_related('team')
    return render(request, 'projects/supervision_requests.html', {'requests': requests_qs})
