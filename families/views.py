"""
families/views.py
List, Detail, Create, Edit, Delete – Family and FamilyMember
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from accounts.models import CustomUser
from accounts.views import role_required
from .models import Family, FamilyMember
from .forms import FamilyForm, FamilyMemberForm


# ── Family CRUD ───────────────────────────────────────────────────────────────

@login_required
def family_list_view(request):
    user = request.user

    if user.is_superuser or user.role in (CustomUser.Role.ADMIN, CustomUser.Role.TALATHI):
        query    = request.GET.get('q', '')
        families = Family.objects.prefetch_related('members').order_by('head_name')
        if query:
            families = families.filter(
                Q(head_name__icontains=query) |
                Q(village__icontains=query)   |
                Q(ration_card__icontains=query)
            )
        return render(request, 'families/family_list.html', {
            'families': families, 'query': query
        })

    # Family head sees only their own family
    try:
        family = Family.objects.get(head_user=user)
        return redirect('families:family_detail', pk=family.pk)
    except Family.DoesNotExist:
        messages.warning(request, "No family linked to your account yet.")
        return render(request, 'families/family_list.html', {'families': []})


@login_required
def family_detail_view(request, pk):
    family  = get_object_or_404(Family, pk=pk)
    user    = request.user

    # Family heads can only see their own family
    if user.role == CustomUser.Role.FAMILY and not user.is_superuser:
        if not hasattr(user, 'headed_family') or user.headed_family.pk != pk:
            messages.error(request, "Access denied.")
            return redirect('families:family_list')

    members   = family.members.all().order_by('relation')
    documents = family.documents.order_by('-uploaded_at')
    return render(request, 'families/family_detail.html', {
        'family': family, 'members': members, 'documents': documents
    })


@login_required
@role_required(CustomUser.Role.ADMIN, CustomUser.Role.TALATHI)
def family_create_view(request):
    form = FamilyForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        family = form.save(commit=False)
        family.created_by = request.user
        family.save()
        messages.success(request, f"Family '{family.head_name}' created successfully.")
        return redirect('families:family_detail', pk=family.pk)
    return render(request, 'families/family_form.html', {'form': form, 'action': 'Create'})


@login_required
@role_required(CustomUser.Role.ADMIN, CustomUser.Role.TALATHI)
def family_edit_view(request, pk):
    family = get_object_or_404(Family, pk=pk)
    form   = FamilyForm(request.POST or None, instance=family)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Family updated successfully.")
        return redirect('families:family_detail', pk=family.pk)
    return render(request, 'families/family_form.html', {
        'form': form, 'family': family, 'action': 'Edit'
    })


@login_required
@role_required(CustomUser.Role.ADMIN)
def family_delete_view(request, pk):
    family = get_object_or_404(Family, pk=pk)
    if request.method == 'POST':
        name = family.head_name
        family.delete()
        messages.success(request, f"Family '{name}' deleted.")
        return redirect('families:family_list')
    return render(request, 'families/family_confirm_delete.html', {'family': family})


# ── FamilyMember CRUD ─────────────────────────────────────────────────────────

@login_required
@role_required(CustomUser.Role.ADMIN, CustomUser.Role.TALATHI)
def member_add_view(request, family_pk):
    family = get_object_or_404(Family, pk=family_pk)
    form   = FamilyMemberForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        member        = form.save(commit=False)
        member.family = family
        member.save()
        messages.success(request, f"Member '{member.full_name}' added.")
        return redirect('families:family_detail', pk=family_pk)
    return render(request, 'families/member_form.html', {
        'form': form, 'family': family, 'action': 'Add'
    })


@login_required
@role_required(CustomUser.Role.ADMIN, CustomUser.Role.TALATHI)
def member_edit_view(request, pk):
    member = get_object_or_404(FamilyMember, pk=pk)
    form   = FamilyMemberForm(request.POST or None, instance=member)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Member updated.")
        return redirect('families:family_detail', pk=member.family.pk)
    return render(request, 'families/member_form.html', {
        'form': form, 'family': member.family, 'action': 'Edit'
    })


@login_required
@role_required(CustomUser.Role.ADMIN)
def member_delete_view(request, pk):
    member = get_object_or_404(FamilyMember, pk=pk)
    family_pk = member.family.pk
    if request.method == 'POST':
        member.delete()
        messages.success(request, "Member removed.")
        return redirect('families:family_detail', pk=family_pk)
    return render(request, 'families/member_confirm_delete.html', {'member': member})
