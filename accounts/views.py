"""
accounts/views.py
Login, Logout, Register, Dashboard, User Approval
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count

from .models import CustomUser
from .forms import LoginForm, RegisterForm, UserEditForm
from families.models import Family
from documents.models import Document


# ── Auth helpers ──────────────────────────────────────────────────────────────

def role_required(*roles):
    """Decorator: restrict view to users with one of the given roles."""
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('accounts:login')
            if request.user.role not in roles and not request.user.is_superuser:
                messages.error(request, "You don't have permission to access this page.")
                return redirect('accounts:dashboard')
            return view_func(request, *args, **kwargs)
        wrapper.__name__ = view_func.__name__
        return wrapper
    return decorator


# ── Login / Logout / Register ─────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if not user.can_access():
            messages.warning(request, "Your account is pending admin approval.")
            return redirect('accounts:login')
        login(request, user)
        messages.success(request, f"Welcome back, {user.get_full_name() or user.username}!")
        return redirect('accounts:dashboard')

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('accounts:login')


def register_view(request):
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Registration successful! Please wait for admin approval.")
        return redirect('accounts:login')
    return render(request, 'accounts/register.html', {'form': form})


# ── Dashboard ─────────────────────────────────────────────────────────────────

@login_required
def dashboard_view(request):
    user = request.user
    ctx = {}

    if user.is_superuser or user.role in (CustomUser.Role.ADMIN, CustomUser.Role.TALATHI):
        ctx['total_families']   = Family.objects.count()
        ctx['total_documents']  = Document.objects.count()
        ctx['pending_users']    = CustomUser.objects.filter(is_approved=False).count()
        ctx['pending_docs']     = Document.objects.filter(status='PENDING').count()
        ctx['recent_families']  = Family.objects.order_by('-created_at')[:5]
        ctx['recent_documents'] = Document.objects.order_by('-uploaded_at')[:5]
    else:
        # Family head sees only their own data
        try:
            family = Family.objects.get(head_user=user)
            ctx['family']     = family
            ctx['documents']  = Document.objects.filter(family=family).order_by('-uploaded_at')[:10]
            ctx['doc_count']  = Document.objects.filter(family=family).count()
        except Family.DoesNotExist:
            ctx['family'] = None

    return render(request, 'accounts/dashboard.html', ctx)


# ── User Management (Admin / Talathi only) ────────────────────────────────────

@login_required
@role_required(CustomUser.Role.ADMIN, CustomUser.Role.TALATHI)
def user_list_view(request):
    users = CustomUser.objects.all().order_by('-created_at')
    return render(request, 'accounts/user_list.html', {'users': users})


@login_required
@role_required(CustomUser.Role.ADMIN)
def approve_user_view(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    user.is_approved = True
    user.save()
    messages.success(request, f"{user.get_full_name()} has been approved.")
    return redirect('accounts:user_list')


@login_required
@role_required(CustomUser.Role.ADMIN)
def edit_user_view(request, pk):
    target = get_object_or_404(CustomUser, pk=pk)
    form   = UserEditForm(request.POST or None, request.FILES or None, instance=target)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "User updated successfully.")
        return redirect('accounts:user_list')
    return render(request, 'accounts/edit_user.html', {'form': form, 'target': target})


@login_required
def profile_view(request):
    form = UserEditForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'form': form})
