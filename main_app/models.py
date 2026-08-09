from django.conf import settings
from django.db import models


def avatar_upload_path(instance, filename):
    """Generate upload path for user avatars."""
    ext = filename.split('.')[-1]
    return f'avatars/user_{instance.user.id}/avatar.{ext}'


class UserProfile(models.Model):
    """Additional account details that are not stored on Django's user model."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    phone_number = models.CharField(max_length=32, blank=True)
    birth_date = models.DateField(blank=True, null=True)
    avatar = models.ImageField(
        upload_to=avatar_upload_path,
        blank=True,
        null=True,
        help_text="Upload a small profile picture (recommended: 150x150 pixels)."
    )

    def __str__(self):
        return f"{self.user.get_username()}'s profile"

    @property
    def has_avatar(self):
        """Check if user has uploaded an avatar."""
        return bool(self.avatar and self.avatar.name)