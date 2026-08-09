from allauth.account.models import EmailAddress
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from .models import UserProfile

User = get_user_model()


class AccountDetailsForm(forms.ModelForm):
    """Edit the account details stored on Django's user model."""

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(
            attrs={
                "autocomplete": "email",
                "placeholder": "you@example.com",
            }
        ),
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
        widgets = {
            "first_name": forms.TextInput(
                attrs={"autocomplete": "given-name", "placeholder": "First name"}
            ),
            "last_name": forms.TextInput(
                attrs={"autocomplete": "family-name", "placeholder": "Last name"}
            ),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        user_conflict = (
            User.objects.exclude(pk=self.instance.pk)
            .filter(email__iexact=email)
            .exists()
        )
        allauth_conflict = (
            EmailAddress.objects.exclude(user=self.instance)
            .filter(email__iexact=email)
            .exists()
        )
        if user_conflict or allauth_conflict:
            raise forms.ValidationError(
                "An account already exists with this email address."
            )

        return email


class UserProfileForm(forms.ModelForm):
    """Edit the additional details stored on a user's profile."""

    clear_avatar = forms.BooleanField(
        required=False,
        label="Remove current avatar",
        widget=forms.CheckboxInput(attrs={"class": "avatar-clear-checkbox"}),
    )

    class Meta:
        model = UserProfile
        fields = ("phone_number", "birth_date", "avatar")
        labels = {
            "phone_number": "Phone number",
            "birth_date": "Birth date",
            "avatar": "Profile picture",
        }
        widgets = {
            "phone_number": forms.TextInput(
                attrs={
                    "type": "tel",
                    "autocomplete": "tel",
                    "placeholder": "Phone number",
                }
            ),
            "birth_date": forms.DateInput(
                attrs={"type": "date", "autocomplete": "bday"},
                format="%Y-%m-%d",
            ),
            "avatar": forms.FileInput(
                attrs={
                    "accept": "image/*",
                    "class": "avatar-input",
                }
            ),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.cleaned_data.get("clear_avatar") and instance.avatar:
            # Delete the old avatar file
            instance.avatar.delete(save=False)
            instance.avatar = None
        if commit:
            instance.save()
        return instance


# =============================================================================
# Admin Forms
# =============================================================================


class AdminUserEditForm(forms.ModelForm):
    """Admin form to edit user details."""

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"placeholder": "user@example.com"}),
    )

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "is_active", "is_staff")
        widgets = {
            "username": forms.TextInput(attrs={"placeholder": "Username"}),
            "first_name": forms.TextInput(attrs={"placeholder": "First name"}),
            "last_name": forms.TextInput(attrs={"placeholder": "Last name"}),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        user_conflict = (
            User.objects.exclude(pk=self.instance.pk)
            .filter(email__iexact=email)
            .exists()
        )
        allauth_conflict = (
            EmailAddress.objects.exclude(user=self.instance)
            .filter(email__iexact=email)
            .exists()
        )
        if user_conflict or allauth_conflict:
            raise forms.ValidationError(
                "An account already exists with this email address."
            )
        return email


class AdminPasswordResetForm(forms.Form):
    """Admin form to reset a user's password."""

    new_password = forms.CharField(
        label="New Password",
        widget=forms.PasswordInput(attrs={"placeholder": "Enter new password"}),
        min_length=8,
    )
    confirm_password = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={"placeholder": "Confirm new password"}),
    )

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get("new_password")
        confirm_password = cleaned_data.get("confirm_password")

        if new_password and confirm_password and new_password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data


class GroupForm(forms.ModelForm):
    """Form to create or edit a group."""

    class Meta:
        model = Group
        fields = ("name",)
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Group name"}),
        }


class GroupMembershipForm(forms.Form):
    """Form to add a user to a group."""

    user = forms.ModelChoiceField(
        queryset=User.objects.all(),
        label="Select User",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
