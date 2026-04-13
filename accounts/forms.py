"""
accounts/forms.py
Login + Registration forms
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import CustomUser


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
        })
    )


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'})
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mobile number'})
    )
    village_name = forms.CharField(
        max_length=100,
        initial='Gaav',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3})
    )

    class Meta:
        model  = CustomUser
        fields = [
            'username', 'first_name', 'last_name', 'email',
            'phone', 'village_name', 'address',
            'password1', 'password2',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in ['username', 'password1', 'password2']:
            self.fields[field].widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role        = CustomUser.Role.FAMILY   # default; admin changes if needed
        user.is_approved = False                    # requires admin approval
        if commit:
            user.save()
        return user


class UserEditForm(forms.ModelForm):
    """Admin / Talathi editing a user record."""
    class Meta:
        model  = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone',
                  'village_name', 'address', 'role', 'is_approved', 'profile_pic']
        widgets = {
            'first_name':   forms.TextInput(attrs={'class': 'form-control'}),
            'last_name':    forms.TextInput(attrs={'class': 'form-control'}),
            'email':        forms.EmailInput(attrs={'class': 'form-control'}),
            'phone':        forms.TextInput(attrs={'class': 'form-control'}),
            'village_name': forms.TextInput(attrs={'class': 'form-control'}),
            'address':      forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'role':         forms.Select(attrs={'class': 'form-select'}),
        }
