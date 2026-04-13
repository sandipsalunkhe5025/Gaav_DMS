"""
gaav_dms/config/urls.py
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

urlpatterns = [
    path('', lambda request: redirect('accounts:dashboard'), name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('families/', include('families.urls', namespace='families')),
    path('documents/', include('documents.urls', namespace='documents')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Admin site customization
admin.site.site_header  = "Gaav DMS Admin"
admin.site.site_title   = "गाव डिजिटल डॉक्युमेंट सिस्टम"
admin.site.index_title  = "Administration Panel"
