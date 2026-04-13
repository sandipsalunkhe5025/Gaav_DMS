"""
documents/views.py
List, Upload, Download (with counter), Verify/Reject, Delete
"""
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404
from django.utils import timezone
from django.db.models import Q

from accounts.models import CustomUser
from accounts.views import role_required
from families.models import Family
from .models import Document, DocumentCategory
from .forms import DocumentUploadForm, DocumentVerifyForm, DocumentCategoryForm


# ── Document List ─────────────────────────────────────────────────────────────

@login_required
def document_list_view(request):
    user = request.user
    query    = request.GET.get('q', '')
    status   = request.GET.get('status', '')
    category = request.GET.get('category', '')

    if user.is_superuser or user.role in (CustomUser.Role.ADMIN, CustomUser.Role.TALATHI):
        docs = Document.objects.select_related('family', 'category', 'uploaded_by').all()
    else:
        # Family head: own documents only
        try:
            family = Family.objects.get(head_user=user)
            docs   = Document.objects.filter(family=family)
        except Family.DoesNotExist:
            docs = Document.objects.none()

    if query:
        docs = docs.filter(Q(title__icontains=query) | Q(family__head_name__icontains=query))
    if status:
        docs = docs.filter(status=status)
    if category:
        docs = docs.filter(category_id=category)

    categories = DocumentCategory.objects.filter(is_active=True)
    return render(request, 'documents/document_list.html', {
        'documents':  docs.order_by('-uploaded_at'),
        'categories': categories,
        'query':      query,
        'sel_status': status,
        'sel_cat':    category,
    })


# ── Upload ────────────────────────────────────────────────────────────────────

@login_required
def document_upload_view(request):
    user = request.user
    form = DocumentUploadForm(request.POST or None, request.FILES or None)

    # Family heads can only upload for their own family
    if user.role == CustomUser.Role.FAMILY and not user.is_superuser:
        try:
            family = Family.objects.get(head_user=user)
            form.fields['family'].queryset = Family.objects.filter(pk=family.pk)
            form.fields['family'].initial  = family
        except Family.DoesNotExist:
            messages.error(request, "No family linked to your account.")
            return redirect('documents:document_list')

    if request.method == 'POST' and form.is_valid():
        doc             = form.save(commit=False)
        doc.uploaded_by = user
        doc.file_size   = request.FILES['file'].size
        doc.save()
        messages.success(request, f"Document '{doc.title}' uploaded successfully.")
        return redirect('documents:document_detail', pk=doc.pk)

    return render(request, 'documents/document_upload.html', {'form': form})


# ── Detail ────────────────────────────────────────────────────────────────────

@login_required
def document_detail_view(request, pk):
    doc  = get_object_or_404(Document, pk=pk)
    user = request.user

    # Access control
    if user.role == CustomUser.Role.FAMILY and not user.is_superuser:
        try:
            family = Family.objects.get(head_user=user)
            if doc.family != family:
                messages.error(request, "Access denied.")
                return redirect('documents:document_list')
        except Family.DoesNotExist:
            return redirect('documents:document_list')

    return render(request, 'documents/document_detail.html', {'doc': doc})


# ── Download ──────────────────────────────────────────────────────────────────

@login_required
def document_download_view(request, pk):
    doc  = get_object_or_404(Document, pk=pk)
    user = request.user

    # Same access control as detail
    if user.role == CustomUser.Role.FAMILY and not user.is_superuser:
        try:
            family = Family.objects.get(head_user=user)
            if doc.family != family:
                raise Http404
        except Family.DoesNotExist:
            raise Http404

    if not doc.file or not os.path.exists(doc.file.path):
        raise Http404("File not found on server.")

    # Increment download counter
    Document.objects.filter(pk=pk).update(download_count=doc.download_count + 1)

    response = FileResponse(open(doc.file.path, 'rb'), as_attachment=True,
                            filename=doc.filename)
    return response


# ── Verify / Reject ───────────────────────────────────────────────────────────

@login_required
@role_required(CustomUser.Role.ADMIN, CustomUser.Role.TALATHI)
def document_verify_view(request, pk):
    doc  = get_object_or_404(Document, pk=pk)
    form = DocumentVerifyForm(request.POST or None, instance=doc)

    if request.method == 'POST' and form.is_valid():
        updated_doc             = form.save(commit=False)
        updated_doc.verified_by = request.user
        updated_doc.verified_at = timezone.now()
        updated_doc.save()
        messages.success(request, f"Document status updated to '{doc.get_status_display()}'.")
        return redirect('documents:document_detail', pk=doc.pk)

    return render(request, 'documents/document_verify.html', {'form': form, 'doc': doc})


# ── Delete ────────────────────────────────────────────────────────────────────

@login_required
@role_required(CustomUser.Role.ADMIN)
def document_delete_view(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        title = doc.title
        # Delete physical file
        if doc.file and os.path.exists(doc.file.path):
            os.remove(doc.file.path)
        doc.delete()
        messages.success(request, f"Document '{title}' deleted.")
        return redirect('documents:document_list')
    return render(request, 'documents/document_confirm_delete.html', {'doc': doc})


# ── Category Management ───────────────────────────────────────────────────────

@login_required
@role_required(CustomUser.Role.ADMIN)
def category_list_view(request):
    categories = DocumentCategory.objects.all()
    return render(request, 'documents/category_list.html', {'categories': categories})


@login_required
@role_required(CustomUser.Role.ADMIN)
def category_create_view(request):
    form = DocumentCategoryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Category created.")
        return redirect('documents:category_list')
    return render(request, 'documents/category_form.html', {'form': form, 'action': 'Create'})


@login_required
@role_required(CustomUser.Role.ADMIN)
def category_edit_view(request, pk):
    cat  = get_object_or_404(DocumentCategory, pk=pk)
    form = DocumentCategoryForm(request.POST or None, instance=cat)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Category updated.")
        return redirect('documents:category_list')
    return render(request, 'documents/category_form.html', {'form': form, 'action': 'Edit', 'cat': cat})
