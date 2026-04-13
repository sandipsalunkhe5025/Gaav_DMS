"""families/admin.py"""
from django.contrib import admin
from .models import Family, FamilyMember


class FamilyMemberInline(admin.TabularInline):
    model  = FamilyMember
    extra  = 1
    fields = ('full_name', 'relation', 'gender', 'date_of_birth', 'occupation', 'is_alive')


@admin.register(Family)
class FamilyAdmin(admin.ModelAdmin):
    list_display   = ('head_name', 'village', 'ward_number', 'ration_card', 'phone', 'member_count', 'created_at')
    list_filter    = ('village', 'ward_number')
    search_fields  = ('head_name', 'ration_card', 'phone', 'village')
    inlines        = [FamilyMemberInline]
    readonly_fields = ('created_at', 'updated_at', 'created_by')

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(FamilyMember)
class FamilyMemberAdmin(admin.ModelAdmin):
    list_display  = ('full_name', 'family', 'relation', 'gender', 'age', 'occupation')
    list_filter   = ('relation', 'gender', 'is_alive')
    search_fields = ('full_name', 'family__head_name', 'aadhar_number')
