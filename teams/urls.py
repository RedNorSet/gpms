from django.urls import path
from . import views

urlpatterns = [
    path('',                     views.team_list_view,   name='team_list'),
    path('create/',              views.team_create_view, name='team_create'),
    path('<int:pk>/',            views.team_detail_view, name='team_detail'),
    path('<int:pk>/invite/',     views.invite_member_view, name='team_invite'),
    path('<int:pk>/leave/',      views.leave_team_view,  name='team_leave'),
]
