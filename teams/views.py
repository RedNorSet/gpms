from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.models import User
from .models import Team, TeamMember
from .forms import TeamForm, InviteMemberForm


@login_required
def team_create_view(request):
    # only students who are not already in a team
    if not request.user.is_student():
        return redirect('dashboard')
    if request.user.team_memberships.exists():
        team = request.user.team_memberships.first().team
        messages.info(request, 'You are already in a team.')
        return redirect('team_detail', pk=team.pk)

    if request.method == 'POST':
        form = TeamForm(request.POST)
        if form.is_valid():
            team = form.save(commit=False)
            team.created_by = request.user
            team.save()
            TeamMember.objects.create(team=team, user=request.user, role='leader')
            messages.success(request, f'Team "{team.name}" created!')
            return redirect('team_detail', pk=team.pk)
    else:
        form = TeamForm()
    return render(request, 'teams/create.html', {'form': form})


@login_required
def team_detail_view(request, pk):
    team = get_object_or_404(Team, pk=pk)

    # students can only see their own team
    if request.user.is_student():
        if not team.memberships.filter(user=request.user).exists():
            messages.error(request, 'You do not have access to this team.')
            return redirect('dashboard')

    members  = team.memberships.select_related('user').all()
    is_leader = team.memberships.filter(user=request.user, role='leader').exists()
    invite_form = InviteMemberForm()

    return render(request, 'teams/detail.html', {
        'team':        team,
        'members':     members,
        'is_leader':   is_leader,
        'invite_form': invite_form,
    })


@login_required
def invite_member_view(request, pk):
    team = get_object_or_404(Team, pk=pk)

    # only the leader can invite
    if not team.memberships.filter(user=request.user, role='leader').exists():
        messages.error(request, 'Only the team leader can invite members.')
        return redirect('team_detail', pk=pk)

    if request.method == 'POST':
        form = InviteMemberForm(request.POST)
        if form.is_valid():
            student_id = form.cleaned_data['student_id']
            try:
                user = User.objects.get(student_id=student_id, role='student')
                if user.team_memberships.exists():
                    messages.error(request, f'{user.full_name} is already in a team.')
                elif user == request.user:
                    messages.error(request, 'You are already in this team.')
                else:
                    TeamMember.objects.create(team=team, user=user, role='member')
                    messages.success(request, f'{user.full_name} added to the team!')
            except User.DoesNotExist:
                messages.error(request, f'No student found with ID "{student_id}".')

    return redirect('team_detail', pk=pk)


@login_required
def leave_team_view(request, pk):
    team = get_object_or_404(Team, pk=pk)
    membership = team.memberships.filter(user=request.user).first()

    if not membership:
        return redirect('dashboard')

    if membership.role == 'leader':
        messages.error(request, 'The leader cannot leave. Transfer leadership first.')
        return redirect('team_detail', pk=pk)

    membership.delete()
    messages.success(request, f'You have left "{team.name}".')
    return redirect('dashboard')


@login_required
def team_list_view(request):
    # coordinators see all teams
    if request.user.is_coordinator():
        teams = Team.objects.prefetch_related('memberships').all()
    else:
        return redirect('dashboard')
    return render(request, 'teams/list.html', {'teams': teams})
