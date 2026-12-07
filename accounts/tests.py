from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from testApp.models import FriendRequest

from .models import Profile

User = get_user_model()

GOOD_PASSWORD = "Sunny-Day-4821"


class SignUpTests(TestCase):
    def test_signup_page_loads(self):
        response = self.client.get(reverse("signup"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create your account")

    def test_signup_creates_user_profile_and_logs_in(self):
        response = self.client.post(reverse("signup"), {
            "username": "newstudent",
            "password1": GOOD_PASSWORD,
            "password2": GOOD_PASSWORD,
            "display_name": "New Student",
            "major": "Computer Science",
        })
        self.assertRedirects(response, reverse("profile"))

        user = User.objects.get(username="newstudent")
        self.assertEqual(user.profile.display_name, "New Student")
        self.assertEqual(user.profile.major, "Computer Science")
        self.assertIn("_auth_user_id", self.client.session)  # logged in

    def test_optional_fields_can_be_blank(self):
        self.client.post(reverse("signup"), {
            "username": "quietone",
            "password1": GOOD_PASSWORD,
            "password2": GOOD_PASSWORD,
        })
        user = User.objects.get(username="quietone")
        self.assertEqual(user.profile.shown_name, "quietone")  # falls back to username

    def test_duplicate_username_rejected(self):
        User.objects.create_user("alice", password=GOOD_PASSWORD)
        response = self.client.post(reverse("signup"), {
            "username": "alice",
            "password1": GOOD_PASSWORD,
            "password2": GOOD_PASSWORD,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(username="alice").count(), 1)

    def test_mismatched_passwords_rejected(self):
        response = self.client.post(reverse("signup"), {
            "username": "newstudent",
            "password1": GOOD_PASSWORD,
            "password2": "something-else-123",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="newstudent").exists())

    def test_weak_password_rejected(self):
        response = self.client.post(reverse("signup"), {
            "username": "newstudent",
            "password1": "12345678",
            "password2": "12345678",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="newstudent").exists())

    def test_logged_in_user_is_sent_to_profile(self):
        User.objects.create_user("alice", password=GOOD_PASSWORD)
        self.client.login(username="alice", password=GOOD_PASSWORD)
        response = self.client.get(reverse("signup"))
        self.assertRedirects(response, reverse("profile"))

    def test_every_new_user_gets_a_profile(self):
        user = User.objects.create_user("bob", password=GOOD_PASSWORD)
        self.assertTrue(Profile.objects.filter(user=user).exists())


class ProfileTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password=GOOD_PASSWORD)
        self.bob = User.objects.create_user("bob", password=GOOD_PASSWORD)

    def login(self, username="alice"):
        self.client.login(username=username, password=GOOD_PASSWORD)

    def test_profile_requires_login(self):
        for name in ("profile", "profile_edit", "delete_account"):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302, name)
            self.assertIn("/accounts/login/", response["Location"], name)

    def test_profile_page_shows_info(self):
        self.alice.profile.display_name = "Alice Smith"
        self.alice.profile.major = "Biology"
        self.alice.profile.save()
        self.login()
        response = self.client.get(reverse("profile"))
        self.assertContains(response, "Alice Smith")
        self.assertContains(response, "@alice")
        self.assertContains(response, "Biology")

    def test_profile_counts_only_accepted_friends(self):
        FriendRequest.objects.create(sender=self.bob, receiver=self.alice, status="accepted")
        carol = User.objects.create_user("carol", password=GOOD_PASSWORD)
        FriendRequest.objects.create(sender=carol, receiver=self.alice, status="pending")
        self.login()
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.context["friend_count"], 1)

    def test_user_without_profile_still_works(self):
        # Simulates an account created before the Profile model existed.
        Profile.objects.filter(user=self.alice).delete()
        self.login()
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Profile.objects.filter(user=self.alice).exists())

    def test_edit_profile_saves_changes(self):
        self.login()
        response = self.client.post(reverse("profile_edit"), {
            "display_name": "Ally",
            "major": "Math",
            "bio": "Coffee and calculus.",
        })
        self.assertRedirects(response, reverse("profile"))
        self.alice.profile.refresh_from_db()
        self.assertEqual(self.alice.profile.display_name, "Ally")
        self.assertEqual(self.alice.profile.major, "Math")
        self.assertEqual(self.alice.profile.bio, "Coffee and calculus.")

    def test_edit_only_changes_own_profile(self):
        self.login()
        self.client.post(reverse("profile_edit"), {"display_name": "Ally", "major": "", "bio": ""})
        self.bob.profile.refresh_from_db()
        self.assertEqual(self.bob.profile.display_name, "")

    def test_bio_over_300_characters_rejected(self):
        self.login()
        response = self.client.post(reverse("profile_edit"), {
            "display_name": "", "major": "", "bio": "x" * 301,
        })
        self.assertEqual(response.status_code, 200)
        self.alice.profile.refresh_from_db()
        self.assertEqual(self.alice.profile.bio, "")


class DeleteAccountTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password=GOOD_PASSWORD)
        self.bob = User.objects.create_user("bob", password=GOOD_PASSWORD)
        self.client.login(username="alice", password=GOOD_PASSWORD)

    def test_wrong_password_does_not_delete(self):
        response = self.client.post(reverse("delete_account"), {"password": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username="alice").exists())

    def test_get_does_not_delete(self):
        self.client.get(reverse("delete_account"))
        self.assertTrue(User.objects.filter(username="alice").exists())

    def test_correct_password_deletes_account_and_logs_out(self):
        response = self.client.post(reverse("delete_account"), {"password": GOOD_PASSWORD})
        self.assertRedirects(response, reverse("home"), fetch_redirect_response=False)
        self.assertFalse(User.objects.filter(username="alice").exists())
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_deleting_account_removes_its_friend_requests(self):
        FriendRequest.objects.create(sender=self.alice, receiver=self.bob, status="accepted")
        self.client.post(reverse("delete_account"), {"password": GOOD_PASSWORD})
        self.assertEqual(FriendRequest.objects.count(), 0)
        self.assertTrue(User.objects.filter(username="bob").exists())  # friend is untouched
