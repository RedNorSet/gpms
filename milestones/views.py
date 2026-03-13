from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from projects.models import Project
from notifications.utils import notify, notify_many
from .models import Milestone, Deliverable, Feedback
from .forms import MilestoneForm, DeliverableForm, FeedbackForm


@login_required
def milestone_create_view(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)

    if not (request.user.is_supervisor() and project.supervisor == request.user) \
            and not request.user.is_coordinator():
        messages.error(request, 'Only the assigned supervisor can create milestones.')
        return redirect('project_detail', pk=project_pk)

    if request.method == 'POST':
        form = MilestoneForm(request.POST)
        if form.is_valid():
            milestone = form.save(commit=False)
            milestone.project    = project
            milestone.created_by = request.user
            milestone.save()
            # notify team members about the new milestone
            team_users = [m.user for m in project.team.memberships.select_related('user')]
            notify_many(
                team_users,
                'deadline',
                f'New Milestone: {milestone.title}',
                f'A new milestone "{milestone.title}" has been added to "{project.title}". '
                f'Due: {milestone.due_date.strftime("%b %d, %Y")}.',
                f'/milestones/{milestone.pk}/',
            )
            messages.success(request, f'Milestone "{milestone.title}" created.')
            return redirect('project_detail', pk=project_pk)
    else:
        form = MilestoneForm()

    return render(request, 'milestones/create.html', {'form': form, 'project': project})


@login_required
def milestone_detail_view(request, pk):
    milestone   = get_object_or_404(Milestone, pk=pk)
    project     = milestone.project
    deliverables = milestone.deliverables.all()
    upload_form  = DeliverableForm()
    feedback_form = FeedbackForm()

    # access control
    if request.user.is_student():
        if not project.team.memberships.filter(user=request.user).exists():
            return redirect('dashboard')
    elif request.user.is_supervisor():
        if project.supervisor != request.user:
            return redirect('dashboard')

    return render(request, 'milestones/detail.html', {
        'milestone':    milestone,
        'project':      project,
        'deliverables': deliverables,
        'upload_form':  upload_form,
        'feedback_form': feedback_form,
    })


@login_required
def upload_deliverable_view(request, pk):
    milestone = get_object_or_404(Milestone, pk=pk)
    project   = milestone.project

    if not request.user.is_student():
        return redirect('milestone_detail', pk=pk)
    if not project.team.memberships.filter(user=request.user).exists():
        return redirect('dashboard')

    if request.method == 'POST':
        form = DeliverableForm(request.POST, request.FILES)
        if form.is_valid():
            deliverable             = form.save(commit=False)
            deliverable.milestone   = milestone
            deliverable.uploaded_by = request.user
            deliverable.save()
            milestone.status = 'submitted'
            milestone.save()
            # notify supervisor
            if project.supervisor:
                notify(
                    project.supervisor,
                    'feedback',
                    f'New Deliverable: {milestone.title}',
                    f'{request.user} uploaded a deliverable for "{milestone.title}" in "{project.title}".',
                    f'/milestones/{milestone.pk}/',
                )
            messages.success(request, 'Deliverable uploaded successfully.')
        else:
            messages.error(request, 'Please select a file to upload.')

    return redirect('milestone_detail', pk=pk)


@login_required
def review_deliverable_view(request, pk):
    deliverable = get_object_or_404(Deliverable, pk=pk)
    milestone   = deliverable.milestone
    project     = milestone.project

    if not request.user.is_supervisor() or project.supervisor != request.user:
        messages.error(request, 'Only the assigned supervisor can leave feedback.')
        return redirect('milestone_detail', pk=milestone.pk)

    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback             = form.save(commit=False)
            feedback.deliverable = deliverable
            feedback.given_by    = request.user
            feedback.save()
            # if score given, mark milestone approved
            if feedback.score is not None:
                milestone.status = 'approved'
                milestone.save()
            # notify team members
            team_users = [m.user for m in project.team.memberships.select_related('user')]
            score_str = f' Score: {feedback.score}/100.' if feedback.score is not None else ''
            notify_many(
                team_users,
                'feedback',
                f'Feedback on: {milestone.title}',
                f'{request.user} reviewed your deliverable for "{milestone.title}".{score_str}',
                f'/milestones/{milestone.pk}/',
            )
            messages.success(request, 'Feedback submitted.')

    return redirect('milestone_detail', pk=milestone.pk)
