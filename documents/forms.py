"""documents/forms.py"""
from django import forms
from .models import Document, DocumentCategory

_ctrl = {'class': 'form-control'}
_sel  = {'class': 'form-select'}


class DocumentUploadForm(forms.ModelForm):
    class Meta:
        model  = Document
        fields = ['family', 'member', 'category', 'title', 'description', 'file', 'expiry_date']
        widgets = {
            'family':      forms.Select(attrs=_sel),
            'member':      forms.Select(attrs=_sel),
            'category':    forms.Select(attrs=_sel),
            'title':       forms.TextInput(attrs=_ctrl),
            'description': forms.Textarea(attrs={**_ctrl, 'rows': 3}),
            'file':        forms.ClearableFileInput(attrs=_ctrl),
            'expiry_date': forms.DateInput(attrs={**_ctrl, 'type': 'date'}),
        }

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            import os
            from django.conf import settings
            ext = os.path.splitext(file.name)[1].lower()
            allowed = getattr(settings, 'ALLOWED_DOCUMENT_EXTENSIONS',
                              ['.pdf', '.jpg', '.jpeg', '.png', '.doc', '.docx'])
            if ext not in allowed:
                raise forms.ValidationError(
                    f"File type '{ext}' is not allowed. Allowed: {', '.join(allowed)}"
                )
            max_size = 10 * 1024 * 1024   # 10 MB
            if file.size > max_size:
                raise forms.ValidationError("File size must be under 10 MB.")
        return file


class DocumentVerifyForm(forms.ModelForm):
    class Meta:
        model  = Document
        fields = ['status', 'rejection_reason']
        widgets = {
            'status':           forms.Select(attrs=_sel),
            'rejection_reason': forms.Textarea(attrs={**_ctrl, 'rows': 3,
                                                       'placeholder': 'Required when rejecting…'}),
        }


class DocumentCategoryForm(forms.ModelForm):
    class Meta:
        model  = DocumentCategory
        fields = ['name', 'description', 'icon', 'is_active']
        widgets = {
            'name':        forms.TextInput(attrs=_ctrl),
            'description': forms.Textarea(attrs={**_ctrl, 'rows': 2}),
            'icon':        forms.TextInput(attrs=_ctrl),
        }
