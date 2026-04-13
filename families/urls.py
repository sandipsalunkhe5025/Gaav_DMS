"""families/urls.py"""
from django.urls import path
from . import views

app_name = 'families'

urlpatterns = [
    path('',                            views.family_list_view,   name='family_list'),
    path('create/',                     views.family_create_view, name='family_create'),
    path('<int:pk>/',                   views.family_detail_view, name='family_detail'),
    path('<int:pk>/edit/',              views.family_edit_view,   name='family_edit'),
    path('<int:pk>/delete/',            views.family_delete_view, name='family_delete'),
    path('<int:family_pk>/member/add/', views.member_add_view,    name='member_add'),
    path('member/<int:pk>/edit/',       views.member_edit_view,   name='member_edit'),
    path('member/<int:pk>/delete/',     views.member_delete_view, name='member_delete'),
]
