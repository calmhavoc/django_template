from allauth.account.models import EmailAddress
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    AccountDetailsForm,
    AdminPasswordResetForm,
    AdminUserEditForm,
    GroupForm,
    GroupMembershipForm,
    UserProfileForm,
)
from .models import UserProfile

User = get_user_model()


def staff_required(view_func):
    """Decorator that requires the user to be staff."""
    return user_passes_test(lambda u: u.is_staff)(login_required(view_func))


def _sync_primary_email(request, user, email):
    """Keep allauth's primary address aligned with the user's email field."""

    email = email.lower()
    primary = EmailAddress.objects.get_primary(user)
    matching_address = (
        EmailAddress.objects.filter(user=user, email__iexact=email)
        .order_by("-primary", "pk")
        .first()
    )

    if matching_address is not None:
        if matching_address.email != email:
            matching_address.email = email
            matching_address.save(update_fields=["email"])

        if not matching_address.primary:
            matching_address.set_as_primary()
            if primary is not None and primary.pk != matching_address.pk:
                primary.delete()
        return

    if primary is not None:
        primary.email = email
        primary.verified = False
        primary.save(update_fields=["email", "verified"])
        return

    new_address = EmailAddress.objects.add_email(
        request,
        user,
        email,
        confirm=False,
    )
    new_address.set_as_primary()


@login_required
def dashboard(request):
    """Main dashboard view."""
    return render(request, "main_app/dashboard.html")


@login_required
def main_app_home(request):
    """Placeholder view for main_app functionality (to be implemented later)."""
    return render(request, "main_app/main_app.html")


@login_required
def user_profile(request):
    """Display and update the signed-in user's account and profile details."""

    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        account_form = AccountDetailsForm(
            request.POST,
            instance=request.user,
            prefix="account",
        )
        profile_form = UserProfileForm(
            request.POST,
            request.FILES,
            instance=profile,
            prefix="profile",
        )

        account_is_valid = account_form.is_valid()
        profile_is_valid = profile_form.is_valid()

        if account_is_valid and profile_is_valid:
            with transaction.atomic():
                user = account_form.save()
                profile_form.save()
                _sync_primary_email(request, user, user.email)

            messages.success(request, "Your profile has been updated.")
            return redirect("user_profile")
    else:
        account_form = AccountDetailsForm(
            instance=request.user,
            prefix="account",
        )
        profile_form = UserProfileForm(
            instance=profile,
            prefix="profile",
        )

    return render(
        request,
        "main_app/user_profile.html",
        {
            "account_form": account_form,
            "profile_form": profile_form,
        },
    )


# =============================================================================
# Custom Admin Views
# =============================================================================


@staff_required
def admin_dashboard(request):
    """Admin dashboard with overview statistics."""
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    total_groups = Group.objects.count()

    return render(
        request,
        "main_app/admin_dashboard.html",
        {
            "total_users": total_users,
            "active_users": active_users,
            "staff_users": staff_users,
            "total_groups": total_groups,
        },
    )


@staff_required
def admin_users(request):
    """List all users with search and filter functionality."""
    search_query = request.GET.get("q", "").strip()
    status_filter = request.GET.get("status", "")

    users = User.objects.all().order_by("-date_joined")

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
        )

    if status_filter == "active":
        users = users.filter(is_active=True)
    elif status_filter == "inactive":
        users = users.filter(is_active=False)
    elif status_filter == "staff":
        users = users.filter(is_staff=True)

    paginator = Paginator(users, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "main_app/admin_users.html",
        {
            "page_obj": page_obj,
            "search_query": search_query,
            "status_filter": status_filter,
        },
    )


@staff_required
def admin_user_detail(request, user_id):
    """View and edit a specific user's details."""
    target_user = get_object_or_404(User, pk=user_id)

    if request.method == "POST":
        form = AdminUserEditForm(request.POST, instance=target_user)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                _sync_primary_email(request, user, user.email)
            messages.success(request, f"User '{target_user.username}' has been updated.")
            return redirect("admin_user_detail", user_id=user_id)
    else:
        form = AdminUserEditForm(instance=target_user)

    user_groups = target_user.groups.all()

    return render(
        request,
        "main_app/admin_user_detail.html",
        {
            "target_user": target_user,
            "form": form,
            "user_groups": user_groups,
        },
    )


@staff_required
def admin_user_reset_password(request, user_id):
    """Reset a user's password."""
    target_user = get_object_or_404(User, pk=user_id)

    if request.method == "POST":
        form = AdminPasswordResetForm(request.POST)
        if form.is_valid():
            target_user.set_password(form.cleaned_data["new_password"])
            target_user.save()
            messages.success(
                request, f"Password for '{target_user.username}' has been reset."
            )
            return redirect("admin_user_detail", user_id=user_id)
    else:
        form = AdminPasswordResetForm()

    return render(
        request,
        "main_app/admin_user_reset_password.html",
        {
            "target_user": target_user,
            "form": form,
        },
    )


@staff_required
def admin_groups(request):
    """List all groups."""
    groups = Group.objects.all().order_by("name")

    return render(
        request,
        "main_app/admin_groups.html",
        {
            "groups": groups,
        },
    )


@staff_required
def admin_group_create(request):
    """Create a new group."""
    if request.method == "POST":
        form = GroupForm(request.POST)
        if form.is_valid():
            group = form.save()
            messages.success(request, f"Group '{group.name}' has been created.")
            return redirect("admin_group_detail", group_id=group.pk)
    else:
        form = GroupForm()

    return render(
        request,
        "main_app/admin_group_form.html",
        {
            "form": form,
            "is_edit": False,
        },
    )


@staff_required
def admin_group_detail(request, group_id):
    """View and manage a group's members."""
    group = get_object_or_404(Group, pk=group_id)
    members = group.user_set.all().order_by("username")

    # Handle group name edit
    if request.method == "POST" and "edit_group" in request.POST:
        group_form = GroupForm(request.POST, instance=group)
        if group_form.is_valid():
            group_form.save()
            messages.success(request, f"Group '{group.name}' has been updated.")
            return redirect("admin_group_detail", group_id=group_id)
    else:
        group_form = GroupForm(instance=group)

    # Handle adding a member
    if request.method == "POST" and "add_member" in request.POST:
        membership_form = GroupMembershipForm(request.POST)
        if membership_form.is_valid():
            user_to_add = membership_form.cleaned_data["user"]
            if user_to_add not in members:
                group.user_set.add(user_to_add)
                messages.success(
                    request, f"'{user_to_add.username}' has been added to the group."
                )
            else:
                messages.warning(
                    request, f"'{user_to_add.username}' is already in this group."
                )
            return redirect("admin_group_detail", group_id=group_id)
    else:
        membership_form = GroupMembershipForm()

    # Handle removing a member
    if request.method == "POST" and "remove_member" in request.POST:
        user_id_to_remove = request.POST.get("user_id")
        if user_id_to_remove:
            user_to_remove = get_object_or_404(User, pk=user_id_to_remove)
            group.user_set.remove(user_to_remove)
            messages.success(
                request, f"'{user_to_remove.username}' has been removed from the group."
            )
            return redirect("admin_group_detail", group_id=group_id)

    return render(
        request,
        "main_app/admin_group_detail.html",
        {
            "group": group,
            "members": members,
            "group_form": group_form,
            "membership_form": membership_form,
        },
    )


@staff_required
def admin_group_delete(request, group_id):
    """Delete a group."""
    group = get_object_or_404(Group, pk=group_id)

    if request.method == "POST":
        group_name = group.name
        group.delete()
        messages.success(request, f"Group '{group_name}' has been deleted.")
        return redirect("admin_groups")

    return render(
        request,
        "main_app/admin_group_delete.html",
        {
            "group": group,
        },
    )
