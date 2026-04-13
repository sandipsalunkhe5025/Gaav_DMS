"""families/forms.py"""
from django import forms
from .models import Family, FamilyMember

_ctrl = {'class': 'form-control'}
_sel  = {'class': 'form-select'}


class FamilyForm(forms.ModelForm):
    class Meta:
        model  = Family
        fields = ['head_name', 'phone', 'email', 'address', 'village',
                  'ward_number', 'ration_card', 'aadhar_head', 'notes', 'head_user']
        widgets = {
            'head_name':   forms.TextInput(attrs=_ctrl),
            'phone':       forms.TextInput(attrs=_ctrl),
            'email':       forms.EmailInput(attrs=_ctrl),
            'address':     forms.Textarea(attrs={**_ctrl, 'rows': 3}),
            'village':     forms.TextInput(attrs=_ctrl),
            'ward_number': forms.NumberInput(attrs=_ctrl),
            'ration_card': forms.TextInput(attrs=_ctrl),
            'aadhar_head': forms.TextInput(attrs=_ctrl),
            'notes':       forms.Textarea(attrs={**_ctrl, 'rows': 2}),
            'head_user':   forms.Select(attrs=_sel),
        }


class FamilyMemberForm(forms.ModelForm):
    class Meta:
        model  = FamilyMember
        fields = ['full_name', 'relation', 'gender', 'date_of_birth',
                  'aadhar_number', 'education', 'occupation', 'is_alive', 'notes']
        widgets = {
            'full_name':     forms.TextInput(attrs=_ctrl),
            'relation':      forms.Select(attrs=_sel),
            'gender':        forms.Select(attrs=_sel),
            'date_of_birth': forms.DateInput(attrs={**_ctrl, 'type': 'date'}),
            'aadhar_number': forms.TextInput(attrs=_ctrl),
            'education':     forms.TextInput(attrs=_ctrl),
            'occupation':    forms.TextInput(attrs=_ctrl),
            'notes':         forms.Textarea(attrs={**_ctrl, 'rows': 2}),
        }
