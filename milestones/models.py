from django.db import models
from django.conf import settings


class Milestone(models.Model):
    STATUS = [
        ('pending',     'Pending'),
        ('in_progress', 'In Progress'),
        ('submitted',   'Submitted'),
        ('approved',    'Approved'),
        ('overdue',     'Overdue'),
    ]
    project     = models.ForeignKey('projects.Project', on_delete=models.CASCADE,
                                    related_name='milestones')
    title       = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_date    = models.DateField()
    status      = models.CharField(max_length=20, choices=STATUS, default='pending')
    weight      = models.PositiveIntegerField(default=10, help_text='% of final grade')
    created_by  = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['due_date']

    def __str__(self): return f"{self.project.title} — {self.title}"

    def latest_deliverable(self):
        return self.deliverables.filter(is_latest=True).first()


class Deliverable(models.Model):
    milestone   = models.ForeignKey(Milestone, on_delete=models.CASCADE,
                                    related_name='deliverables')
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    file        = models.FileField(upload_to='deliverables/%Y/%m/')
    version     = models.PositiveIntegerField(default=1)
    notes       = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_latest   = models.BooleanField(default=True)

    class Meta:
        ordering = ['-version']

    def __str__(self): return f"{self.milestone.title} — v{self.version}"

    def save(self, *args, **kwargs):
        if self.pk is None:
            # mark all previous versions as not latest
            Deliverable.objects.filter(milestone=self.milestone).update(is_latest=False)
            # auto-increment version number
            last = Deliverable.objects.filter(
                milestone=self.milestone
            ).order_by('-version').first()
            self.version = (last.version + 1) if last else 1
        super().save(*args, **kwargs)

    def filename(self):
        return self.file.name.split('/')[-1]


class Feedback(models.Model):
    deliverable = models.ForeignKey(Deliverable, on_delete=models.CASCADE,
                                    related_name='feedback')
    given_by    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    comment     = models.TextField()
    score       = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self): return f"Feedback on {self.deliverable} by {self.given_by}"
