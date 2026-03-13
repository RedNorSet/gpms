from django.urls import path
from . import views

urlpatterns = [
    path('',                       views.meeting_list_view,   name='meeting_list'),
    path('create/',                views.meeting_create_view, name='meeting_create'),
    path('<int:pk>/',              views.meeting_detail_view, name='meeting_detail'),
    path('<int:pk>/attendance/',   views.log_attendance_view,  name='meeting_attendance'),
    path('<int:pk>/approve/',      views.approve_meeting_view, name='meeting_approve'),
    path('<int:pk>/reject/',       views.reject_meeting_view,  name='meeting_reject'),
]
