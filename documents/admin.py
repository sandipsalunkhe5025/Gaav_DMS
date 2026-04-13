"""documents/admin.py"""
from django.contrib import admin
from .models import Document, DocumentCategory


@admin.register(DocumentCategory)
class DocumentCategoryAdmin(admin.ModelAdmin):
    list_display  = ('name', 'icon', 'is_active', 'created_at')
    list_editable = ('is_active',)
    search_fields = ('name',)


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display   = ('title', 'family', 'category', 'status', 'file_size_kb', 'download_count', 'uploaded_at')
    list_filter    = ('status', 'category', 'family__village')
    search_fields  = ('title', 'family__head_name')
    readonly_fields = ('uploaded_at', 'verified_at', 'uploaded_by', 'verified_by', 'download_count', 'file_size')
    date_hierarchy = 'uploaded_at'

    actions = ['mark_verified', 'mark_rejected']

    @admin.action(description='Mark selected as Verified')
    def mark_verified(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='VERIFIED', verified_by=request.user, verified_at=timezone.now())

    @admin.action(description='Mark selected as Rejected')
    def mark_rejected(self, request, queryset):
        queryset.update(status='REJECTED')
