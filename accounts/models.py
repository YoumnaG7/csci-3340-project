from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Extra, editable information about a user. One Profile per user."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    display_name = models.CharField(max_length=60, blank=True)
    major = models.CharField(max_length=100, blank=True)
    bio = models.TextField(max_length=300, blank=True)

    def __str__(self):
        return f"Profile of {self.user}"

    @property
    def shown_name(self):
        """Display name if the user set one, otherwise their username."""
        return self.display_name or self.user.get_username()
