from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    """Additional account details that are not stored on Django's user model."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    phone_number = models.CharField(max_length=32, blank=True)
    birth_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.get_username()}'s profile"