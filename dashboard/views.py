from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Avg, Count


@login_required
def dashboard_view(request):
    user = request.user
    ctx = {}

    if user.is_student():
        membership = user.team_memberships.select_related('team').first()
        project    = None
        next_milestone = None
        if membership:
            try:
                project = membership.team.project
                next_milestone = project.milestones.filter(
                    status__in=['pending', 'in_progress'],
                    due_date__gte=timezone.now().date()
                ).order_by('due_date').first()
            except Exception:
                pass
        ctx.update({
            'membership':      membership,
            'project':         project,
            'next_milestone':  next_milestone,
        })

    elif user.is_supervisor():
        from projects.models import Project
        from milestones.models import Deliverable
        from meetings.models import Meeting

        projects = Project.objects.filter(supervisor=user)
        week_end = timezone.now() + timezone.timedelta(days=7)
        pending_reviews = Deliverable.objects.filter(
            milestone__project__supervisor=user,
            is_latest=True,
            milestone__status='submitted',
        ).count()
        meetings_this_week = Meeting.objects.filter(
            project__supervisor=user,
            datetime__gte=timezone.now(),
            datetime__lte=week_end,
        ).count()
        at_risk = [p for p in projects if p.is_at_risk()]
        ctx.update({
            'projects':           projects,
            'active_count':       projects.filter(status='active').count(),
            'pending_reviews':    pending_reviews,
            'meetings_this_week': meetings_this_week,
            'at_risk':            at_risk,
        })

    elif user.is_coordinator():
        from teams.models import Team
        from projects.models import Project
        from accounts.models import User as AppUser

        teams    = Team.objects.filter(is_active=True)
        projects = Project.objects.all()
        pending  = projects.filter(status='submitted')
        at_risk  = [p for p in projects if p.is_at_risk()]
        ctx.update({
            'team_count':    teams.count(),
            'project_count': projects.count(),
            'active_count':  projects.filter(status='active').count(),
            'pending_count': pending.count(),
            'pending':       pending.select_related('team'),
            'at_risk':       at_risk,
            'student_count': AppUser.objects.filter(role='student').count(),
            'supervisor_count': AppUser.objects.filter(role='supervisor').count(),
        })

    return render(request, 'dashboard/dashboard.html', ctx)


@login_required
def analytics_view(request):
    if not request.user.is_coordinator():
        return render(request, 'dashboard/dashboard.html', {})

    from projects.models import Project
    from teams.models import Team
    from accounts.models import User as AppUser
    from milestones.models import Milestone, Feedback
    from meetings.models import Meeting

    projects = Project.objects.all()

    # projects by status
    status_labels  = ['Draft', 'Submitted', 'Approved', 'Rejected', 'Active', 'Completed']
    status_keys    = ['draft', 'submitted', 'approved', 'rejected', 'active', 'completed']
    status_counts  = [projects.filter(status=s).count() for s in status_keys]

    # milestone status breakdown
    milestones = Milestone.objects.all()
    ms_labels  = ['Pending', 'In Progress', 'Submitted', 'Approved', 'Overdue']
    ms_keys    = ['pending', 'in_progress', 'submitted', 'approved', 'overdue']
    ms_counts  = [milestones.filter(status=s).count() for s in ms_keys]

    # supervisor load (active projects per supervisor)
    supervisors = AppUser.objects.filter(role='supervisor').annotate(
        load=Count('supervised_projects', filter=__import__('django.db.models', fromlist=['Q']).Q(supervised_projects__status='active'))
    ).order_by('-load')

    # average score per project (from feedback)
    project_scores = []
    for p in projects.filter(status__in=['active', 'completed']):
        avg = Feedback.objects.filter(
            deliverable__milestone__project=p,
            score__isnull=False
        ).aggregate(avg=Avg('score'))['avg']
        if avg is not None:
            project_scores.append({'title': p.title, 'avg': round(avg, 1)})
    project_scores.sort(key=lambda x: x['avg'], reverse=True)

    # at-risk count
    at_risk_count = sum(1 for p in projects if p.is_at_risk())

    ctx = {
        'status_labels': status_labels,
        'status_counts': status_counts,
        'ms_labels':     ms_labels,
        'ms_counts':     ms_counts,
        'supervisors':   supervisors,
        'project_scores': project_scores,
        'at_risk_count': at_risk_count,
        'total_projects': projects.count(),
        'total_teams':   Team.objects.filter(is_active=True).count(),
        'total_students': AppUser.objects.filter(role='student').count(),
        'total_meetings': Meeting.objects.count(),
    }
    return render(request, 'dashboard/analytics.html', ctx)
