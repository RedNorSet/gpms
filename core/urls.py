from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/',      admin.site.urls),
    path('auth/',       include('accounts.urls')),
    path('teams/',      include('teams.urls')),
    path('projects/',   include('projects.urls')),
    path('',            include('milestones.urls')),
    path('meetings/',       include('meetings.urls')),
    path('notifications/',  include('notifications.urls')),
    path('dashboard/',  include('dashboard.urls')),
    path('',            include('dashboard.urls')),   # root → dashboard
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
