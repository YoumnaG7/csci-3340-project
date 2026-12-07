from django.shortcuts import render
from django.contrib.auth.decorators import login_required

# Create your views here.

def home(request):
    return render(request, "home.html")

    
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import FriendRequest, Notification
from django.db.models import Q

# Create your views here.

User = get_user_model()

@login_required
def search_users(request):
    query = request.GET.get("q", "").strip()
    users = User.objects.none()

    if query:
        users = User.objects.exclude(
            id=request.user.id
        ).filter(
            username__icontains=query
        ).order_by("username")[:20]

    return render(request, "testApp/friend_search.html", {
        "query": query,
        "users": users,
    })


@login_required
@require_POST
def send_friend_request(request, user_id):
    receiver = get_object_or_404(User, id=user_id)

    if receiver == request.user:
        messages.error(request, "You cannot send a friend request to yourself.")

    elif FriendRequest.objects.filter(
        sender=request.user,
        receiver=receiver,
        status=FriendRequest.ACCEPTED
    ).exists() or FriendRequest.objects.filter(
        sender=receiver,
        receiver=request.user,
        status=FriendRequest.ACCEPTED
    ).exists():
        messages.info(request, "You are already friends.")

    elif FriendRequest.objects.filter(
        sender=receiver,
        receiver=request.user,
        status=FriendRequest.PENDING
    ).exists():
        messages.info(request, "This user has already sent you a friend request.")

    elif FriendRequest.objects.filter(
        sender=request.user,
        receiver=receiver,
        status=FriendRequest.PENDING
    ).exists():
        messages.info(request, "You already sent this user a friend request.")

    else:
        FriendRequest.objects.create(
            sender=request.user,
            receiver=receiver
        )

        Notification.objects.create(
            recipient=receiver,
            actor=request.user,
            notification_type=Notification.FRIEND_REQUEST
        )

        messages.success(request, "Friend request sent!")

    return redirect("search_users")


@login_required
def incoming_requests(request):
    requests = FriendRequest.objects.filter(
        receiver=request.user,
        status=FriendRequest.PENDING
    ).select_related("sender").order_by("-created_at")

    return render(request, "testApp/incoming_requests.html", {
        "requests": requests
    })


@login_required
@require_POST
def accept_friend_request(request, request_id):
    friend_request = get_object_or_404(
        FriendRequest,
        id=request_id,
        receiver=request.user,
        status=FriendRequest.PENDING
    )

    friend_request.status = FriendRequest.ACCEPTED
    friend_request.save()

    Notification.objects.create(
        recipient=friend_request.sender,
        actor=request.user,
        notification_type=Notification.FRIEND_REQUEST_ACCEPTED
    )

    messages.success(request, "Friend request accepted!")

    return redirect("incoming_requests")


@login_required
@require_POST
def decline_friend_request(request, request_id):
    friend_request = get_object_or_404(
        FriendRequest,
        id=request_id,
        receiver=request.user,
        status=FriendRequest.PENDING
    )

    friend_request.delete()

    messages.info(request, "Friend request declined.")

    return redirect("incoming_requests")

@login_required
def friends_list(request):
    friendships = FriendRequest.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user),
        status=FriendRequest.ACCEPTED
    ).select_related("sender", "receiver")

    friends = []

    for friendship in friendships:
        if friendship.sender_id == request.user.id:
            friends.append(friendship.receiver)
        else:
            friends.append(friendship.sender)

    return render(request, "testApp/friends_list.html", {
        "friends": friends
    })

@login_required
@require_POST
def remove_friend(request, user_id):
    friendship = get_object_or_404(
        FriendRequest.objects.filter(
            Q(sender=request.user, receiver_id=user_id) |
            Q(sender_id=user_id, receiver=request.user),
            status=FriendRequest.ACCEPTED
        )
    )

    friendship.delete()

    messages.success(request, "Friend removed successfully!")

    return redirect("friends_list")


@login_required
def notifications(request):
    user_notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related("actor").order_by("-created_at")

    return render(request, "testApp/notifications.html", {
        "notifications": user_notifications
    })

