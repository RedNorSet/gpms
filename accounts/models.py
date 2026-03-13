from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLES = [
        ('student',     'Student'),
        ('supervisor',  'Supervisor'),
        ('coordinator', 'Coordinator'),
    ]
    role       = models.CharField(max_length=20, choices=ROLES, default='student')
    full_name  = models.CharField(max_length=150, blank=True)
    student_id = models.CharField(max_length=20, blank=True, null=True, unique=True)
    department = models.CharField(max_length=100, blank=True)
    avatar     = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def is_student(self):     return self.role == 'student'
    def is_supervisor(self):  return self.role == 'supervisor'
    def is_coordinator(self): return self.role == 'coordinator'

    def __str__(self): return self.full_name or self.username


class SupervisorProfile(models.Model):
    user      = models.OneToOneField(User, on_delete=models.CASCADE, related_name='supervisor_profile')
    expertise = models.TextField(blank=True)
    max_teams = models.PositiveIntegerField(default=5)
    available = models.BooleanField(default=True)

    def current_load(self):
        return self.user.supervised_projects.filter(status='active').count()

    def is_at_capacity(self):
        return self.current_load() >= self.max_teams

    def __str__(self): return f"{self.user} (Supervisor)"
