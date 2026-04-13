"""accounts/urls.py"""
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/',         views.login_view,       name='login'),
    path('logout/',        views.logout_view,       name='logout'),
    path('register/',      views.register_view,     name='register'),
    path('dashboard/',     views.dashboard_view,    name='dashboard'),
    path('profile/',       views.profile_view,      name='profile'),
    path('users/',         views.user_list_view,    name='user_list'),
    path('users/<int:pk>/approve/', views.approve_user_view, name='approve_user'),
    path('users/<int:pk>/edit/',    views.edit_user_view,    name='edit_user'),
]
