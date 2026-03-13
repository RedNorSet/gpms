from django.urls import path
from . import views

urlpatterns = [
    path('login/',    views.login_view,    name='login'),
    path('logout/',   views.logout_view,   name='logout'),
    path('register/', views.register_view, name='register'),
    path('profile/',      views.profile_view,    name='profile'),
    path('users/',        views.user_list_view,  name='user_list'),
    path('users/create/',    views.create_user_view, name='user_create'),
    path('users/<int:pk>/edit/',    views.edit_user_view,         name='user_edit'),
    path('supervisors/',            views.supervisor_list_view,   name='supervisor_list'),
    path('supervisors/<int:pk>/',   views.supervisor_profile_view, name='supervisor_profile'),
]
