"""documents/urls.py"""
from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    path('',                         views.document_list_view,     name='document_list'),
    path('upload/',                  views.document_upload_view,   name='document_upload'),
    path('<int:pk>/',                views.document_detail_view,   name='document_detail'),
    path('<int:pk>/download/',       views.document_download_view, name='document_download'),
    path('<int:pk>/verify/',         views.document_verify_view,   name='document_verify'),
    path('<int:pk>/delete/',         views.document_delete_view,   name='document_delete'),
    path('categories/',              views.category_list_view,     name='category_list'),
    path('categories/create/',       views.category_create_view,   name='category_create'),
    path('categories/<int:pk>/edit/', views.category_edit_view,   name='category_edit'),
]
