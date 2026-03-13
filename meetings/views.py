from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from projects.models import Project
from notifications.utils import notify, notify_many
from .models import Meeting, Attendance
from .forms import MeetingForm


@login_required
def meeting_list_view(request):
    if request.user.is_student():
        membership = request.user.team_memberships.first()
        if not membership or not hasattr(membership.team, 'project'):
            return render(request, 'meetings/list.html', {'meetings': []})
        meetings = Meeting.objects.filter(project=membership.team.project).order_by('datetime')
    elif request.user.is_supervisor():
        meetings = Meeting.objects.filter(project__supervisor=request.user).order_by('datetime')
    else:
        meetings = Meeting.objects.all().order_by('datetime')
    return render(request, 'meetings/list.html', {'meetings': meetings})


@login_required
def meeting_create_view(request):
    if request.user.is_student():
        membership = request.user.team_memberships.first()
        if not membership or not hasattr(membership.team, 'project'):
            messages.error(request, 'You need an active project to schedule a meeting.')
            return redirect('meeting_list')
        project = membership.team.project
    elif request.user.is_supervisor():
        project_pk = request.GET.get('project')
        if not project_pk:
            messages.error(request, 'Please specify a project.')
            return redirect('meeting_list')
        project = get_object_or_404(Project, pk=project_pk, supervisor=request.user)
    else:
        messages.error(request, 'Coordinators cannot schedule meetings.')
        return redirect('meeting_list')

    if request.method == 'POST':
        form = MeetingForm(request.POST)
        if form.is_valid():
            meeting              = form.save(commit=False)
            meeting.project      = project
            meeting.scheduled_by = request.user
            meeting.save()
            for member in project.team.memberships.select_related('user'):
                Attendance.objects.get_or_create(
                    meeting=meeting, user=member.user,
                    defaults={'status': 'absent'}
                )
            # notify supervisor if student scheduled the meeting
            if request.user.is_student() and project.supervisor:
                notify(
                    project.supervisor,
                    'meeting',
                    f'Meeting Request: {meeting.title}',
                    f'{request.user} scheduled a meeting for "{project.title}" on '
                    f'{meeting.datetime.strftime("%b %d, %Y %H:%M")}. Awaiting your approval.',
                    f'/meetings/{meeting.pk}/',
                )
            messages.success(request, 'Meeting scheduled — awaiting supervisor approval.')
            return redirect('meeting_detail', pk=meeting.pk)
    else:
        form = MeetingForm()
    return render(request, 'meetings/create.html', {'form': form, 'project': project})


@login_required
def meeting_detail_view(request, pk):
    meeting    = get_object_or_404(Meeting, pk=pk)
    project    = meeting.project
    attendance = meeting.attendance.select_related('user').all()

    if request.user.is_student():
        if not project.team.memberships.filter(user=request.user).exists():
            return redirect('dashboard')
    elif request.user.is_supervisor():
        if project.supervisor != request.user:
            return redirect('dashboard')

    return render(request, 'meetings/detail.html', {
        'meeting':    meeting,
        'project':    project,
        'attendance': attendance,
    })


@login_required
def approve_meeting_view(request, pk):
    meeting = get_object_or_404(Meeting, pk=pk)
    project = meeting.project

    if not request.user.is_supervisor() or project.supervisor != request.user:
        messages.error(request, 'Only the assigned supervisor can approve meetings.')
        return redirect('meeting_detail', pk=pk)

    meeting.status = 'approved'
    meeting.supervisor_notes = ''
    meeting.save()

    team_users = [m.user for m in project.team.memberships.select_related('user')]
    notify_many(
        team_users,
        'meeting',
        f'Meeting Approved: {meeting.title}',
        f'Your meeting on {meeting.datetime.strftime("%b %d, %Y %H:%M")} has been approved by {request.user}.',
        f'/meetings/{meeting.pk}/',
    )
    messages.success(request, 'Meeting approved.')
    return redirect('meeting_detail', pk=pk)


@login_required
def reject_meeting_view(request, pk):
    meeting = get_object_or_404(Meeting, pk=pk)
    project = meeting.project

    if not request.user.is_supervisor() or project.supervisor != request.user:
        messages.error(request, 'Only the assigned supervisor can reject meetings.')
        return redirect('meeting_detail', pk=pk)

    if request.method == 'POST':
        notes = request.POST.get('supervisor_notes', '').strip()
        meeting.status = 'rejected'
        meeting.supervisor_notes = notes
        meeting.save()

        team_users = [m.user for m in project.team.memberships.select_related('user')]
        notify_many(
            team_users,
            'meeting',
            f'Meeting Rejected: {meeting.title}',
            f'Your meeting request was rejected by {request.user}. Reason: {notes or "No reason given."}',
            f'/meetings/{meeting.pk}/',
        )
        messages.warning(request, 'Meeting rejected.')
        return redirect('meeting_detail', pk=pk)

    return render(request, 'meetings/reject.html', {'meeting': meeting, 'project': project})


@login_required
def log_attendance_view(request, pk):
    meeting = get_object_or_404(Meeting, pk=pk)
    project = meeting.project

    if not request.user.is_supervisor() or project.supervisor != request.user:
        messages.error(request, 'Only the assigned supervisor can log attendance.')
        return redirect('meeting_detail', pk=pk)

    if request.method == 'POST':
        for record in meeting.attendance.all():
            status = request.POST.get(f'attendance_{record.user.pk}', 'absent')
            record.status = status
            record.save()
        messages.success(request, 'Attendance saved.')
    return redirect('meeting_detail', pk=pk)
