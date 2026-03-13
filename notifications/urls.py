from django.urls import path
from . import views

urlpatterns = [
    path('',           views.notification_list_view, name='notification_list'),
    path('<int:pk>/',  views.mark_read_view,          name='notification_read'),
]
