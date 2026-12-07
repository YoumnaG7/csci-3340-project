from django.conf import settings
from django.db import models
from django.db.models import Q

<<<<<<< HEAD
from testApp.models import FriendRequest
=======
from testApp.models import friend_ids
>>>>>>> c6add014a0e1a6bbd3cb336b44ad2ac17af7bcc3


class EventQuerySet(models.QuerySet):
    def visible_to(self, user):
        """
        THE visibility rule. Use this everywhere events (or their comments)
        are shown to someone. An event is visible if the user:
          - owns it, or
          - is an accepted friend of the owner and visibility == 'friends', or
          - was picked in `shared_with` and visibility == 'selected'
        """
        return self.filter(
            Q(owner=user)
<<<<<<< HEAD
            | Q(visibility=Event.FRIENDS, owner_id__in=FriendRequest.objects.accepted().filter(from_user=user).values_list("to_user", flat=True))
=======
            | Q(visibility=Event.FRIENDS, owner_id__in=friend_ids(user))
>>>>>>> c6add014a0e1a6bbd3cb336b44ad2ac17af7bcc3
            | Q(visibility=Event.SELECTED, shared_with=user)
        ).distinct()


class Event(models.Model):
    PRIVATE = "private"
    FRIENDS = "friends"
    SELECTED = "selected"
    VISIBILITY_CHOICES = [
        (PRIVATE, "Only me"),
        (FRIENDS, "All my friends"),
        (SELECTED, "Selected friends"),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="events", on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    visibility = models.CharField(max_length=10, choices=VISIBILITY_CHOICES, default=FRIENDS)
    shared_with = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="shared_events", blank=True)

    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ["start_time"]

    def __str__(self):
        return f"{self.title} ({self.owner})"


class Comment(models.Model):
    event = models.ForeignKey(Event, related_name="comments", on_delete=models.CASCADE)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return f"{self.author} on {self.event}"
