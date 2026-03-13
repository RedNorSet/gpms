from django.urls import path
from . import views

urlpatterns = [
    path('projects/<int:project_pk>/milestones/create/', views.milestone_create_view, name='milestone_create'),
    path('milestones/<int:pk>/',                         views.milestone_detail_view,  name='milestone_detail'),
    path('milestones/<int:pk>/upload/',                  views.upload_deliverable_view, name='deliverable_upload'),
    path('deliverables/<int:pk>/review/',                views.review_deliverable_view, name='deliverable_review'),
]
