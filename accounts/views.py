from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import RegisterForm, AccountSettingsForm


def _get_safe_next_url(request):
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return None


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.first_name}! Account created as {user.get_role_display()}.")
            next_url = _get_safe_next_url(request)
            return redirect(next_url or 'dashboard_redirect')
        messages.error(request, "Please correct the errors below to complete registration.")
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Logged in as {user.username}.")
            next_url = _get_safe_next_url(request)
            return redirect(next_url or 'dashboard_redirect')
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    for field in form.fields.values():
        field.widget.attrs['class'] = 'form-control'
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been safely logged out.")
    return redirect('home')


@login_required
def dashboard_redirect(request):
    """Routes authenticated users to their role-specific workspace."""
    user = request.user
    if user.is_admin_user():
        return redirect('admin_dashboard')
    elif user.is_teacher_user():
        return redirect('teacher_dashboard')
    return redirect('lesson_catalog')


@login_required
def account_settings(request):
    """Allows any logged-in user to update profile details or change password."""
    profile_form = AccountSettingsForm(instance=request.user)
    password_form = PasswordChangeForm(user=request.user)
    for field in password_form.fields.values():
        field.widget.attrs['class'] = 'form-control'

    if request.method == 'POST':
        action = request.POST.get('action', 'profile')
        if action == 'password':
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            for field in password_form.fields.values():
                field.widget.attrs['class'] = 'form-control'
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Your password has been updated.")
                return redirect('account_settings')
            messages.error(request, "Please correct the password errors below.")
        else:
            profile_form = AccountSettingsForm(request.POST, instance=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, "Account settings saved.")
                return redirect('account_settings')
            messages.error(request, "Please correct the errors below.")

    return render(request, 'accounts/settings.html', {
        'profile_form': profile_form,
        'password_form': password_form,
    })
