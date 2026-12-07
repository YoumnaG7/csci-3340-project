
from django.db import models
from django.conf import settings
from django.db.models import Q


class FriendRequest(models.Model):

    PENDING = "pending"
    ACCEPTED = "accepted"

    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (ACCEPTED, "Accepted"),
    ]

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_friend_requests"
    )

    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="received_friend_requests"
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["sender", "receiver"],
                name="unique_friend_request"
            )
        ]

    def __str__(self):
        return f"{self.sender} sent a friend request to {self.receiver} with status {self.status}"


class Notification(models.Model):

    FRIEND_REQUEST = "friend_request"
    FRIEND_REQUEST_ACCEPTED = "friend_request_accepted"

    NOTIFICATION_TYPES = [
        (FRIEND_REQUEST, "New Friend Request"),
        (FRIEND_REQUEST_ACCEPTED, "Friend Request Accepted"),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications"
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="triggered_notifications"
    )

    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPES
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.recipient}: {self.notification_type}"

def friend_ids(user):
    """Set of user ids who are ACCEPTED friends of `user`."""
    rows = (
        FriendRequest.objects.filter(status=FriendRequest.ACCEPTED)
        .filter(Q(sender=user) | Q(receiver=user))
        .values_list("sender_id", "receiver_id")
    )
    ids = set()
    for a, b in rows:
        ids.add(b if a == user.id else a)
    return ids


def existing_friendship(a, b):
    """Any request between two users, in either direction."""
    return FriendRequest.objects.filter(
        Q(sender=a, receiver=b) | Q(sender=b, receiver=a)
    ).first()