from django.urls import path
from . import views

urlpatterns = [
    path('',                     views.project_list_view,     name='project_list'),
    path('submit/',              views.submit_proposal_view,  name='project_submit'),
    path('<int:pk>/',            views.project_detail_view,   name='project_detail'),
    path('<int:pk>/approve/',    views.approve_project_view,  name='project_approve'),
    path('<int:pk>/assign/',          views.assign_supervisor_view,         name='project_assign'),
    path('request/<int:supervisor_pk>/', views.send_supervision_request_view, name='supervision_request_send'),
    path('requests/',                 views.supervision_requests_view,      name='supervision_requests'),
]
