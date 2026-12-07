from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import redirect, render
from django.utils import timezone

from testApp.models import FriendRequest

from .forms import DeleteAccountForm, ProfileForm, SignUpForm
from .models import Profile


def _profile_for(user):
    """Users created before this app existed won't have a Profile yet."""
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile


def signup(request):
    if request.user.is_authenticated:
        return redirect("profile")

    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to Sharetime! Your account is ready.")
        return redirect("profile")

    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    user = request.user
    friend_count = FriendRequest.objects.filter(
        Q(sender=user) | Q(receiver=user),
        status=FriendRequest.ACCEPTED,
    ).count()
    event_count = user.events.filter(end_time__gte=timezone.now()).count()

    return render(request, "accounts/profile.html", {
        "profile": _profile_for(user),
        "friend_count": friend_count,
        "event_count": event_count,
    })


@login_required
def profile_edit(request):
    form = ProfileForm(request.POST or None, instance=_profile_for(request.user))
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect("profile")

    return render(request, "accounts/profile_edit.html", {"form": form})


@login_required
def delete_account(request):
    form = DeleteAccountForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        user = request.user
        logout(request)
        # Cascades remove the user's profile, friend requests, events and comments.
        user.delete()
        messages.success(request, "Your account has been deleted.")
        return redirect("home")

    return render(request, "accounts/delete_account.html", {"form": form})
