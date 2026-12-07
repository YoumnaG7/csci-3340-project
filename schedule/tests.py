from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

<<<<<<< HEAD
from testApp.models import FriendRequest
=======
from testApp.models import Friendship
>>>>>>> c6add014a0e1a6bbd3cb336b44ad2ac17af7bcc3

from .models import Event

User = get_user_model()


class VisibilityTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="pw")
        self.bob = User.objects.create_user("bob", password="pw")      # accepted friend
        self.carol = User.objects.create_user("carol", password="pw")  # pending only
        self.dave = User.objects.create_user("dave", password="pw")    # stranger
        FriendRequest.objects.create(from_user=self.bob, to_user=self.alice, status="accepted")
        FriendRequest.objects.create(from_user=self.carol, to_user=self.alice, status="pending")

    def make(self, visibility, shared=()):
        now = timezone.now()
        e = Event.objects.create(
            owner=self.alice, title=visibility, start_time=now,
            end_time=now + timedelta(hours=1), visibility=visibility,
        )
        e.shared_with.set(shared)
        return e

    def test_owner_sees_everything(self):
        self.make("private")
        self.assertEqual(Event.objects.visible_to(self.alice).count(), 1)

    def test_private_hidden_from_friend(self):
        self.make("private")
        self.assertEqual(Event.objects.visible_to(self.bob).count(), 0)

    def test_friends_visibility(self):
        self.make("friends")
        self.assertEqual(Event.objects.visible_to(self.bob).count(), 1)
        self.assertEqual(Event.objects.visible_to(self.carol).count(), 0)  # pending != friend
        self.assertEqual(Event.objects.visible_to(self.dave).count(), 0)

    def test_selected_visibility(self):
        self.make("selected", shared=[self.bob])
        self.assertEqual(Event.objects.visible_to(self.bob).count(), 1)
        self.assertEqual(Event.objects.visible_to(self.dave).count(), 0)

    def test_hidden_event_detail_is_404(self):
        e = self.make("private")
        self.client.login(username="bob", password="pw")
        r = self.client.get(reverse("event_detail", args=[e.pk]))
        self.assertEqual(r.status_code, 404)

    def test_cannot_comment_on_hidden_event(self):
        e = self.make("private")
        self.client.login(username="dave", password="pw")
        self.client.post(reverse("event_detail", args=[e.pk]), {"text": "hi"})
        self.assertEqual(e.comments.count(), 0)
