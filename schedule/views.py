from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import CommentForm, EventForm
from .models import Event

User = get_user_model()


@login_required
def my_schedule(request):
    events = Event.objects.filter(owner=request.user, end_time__gte=timezone.now())
    return render(request, "schedule/event_list.html", {
        "title": "My schedule", "events": events, "show_owner": False,
    })


@login_required
def feed(request):
    """Upcoming events from other people that the current user is allowed to see."""
    events = (
        Event.objects.visible_to(request.user)
        .exclude(owner=request.user)
        .filter(end_time__gte=timezone.now())
        .select_related("owner")
    )
    return render(request, "schedule/event_list.html", {
        "title": "Friends' schedules", "events": events, "show_owner": True,
    })


@login_required
def user_schedule(request, username):
    target = get_object_or_404(User, username=username)
    events = (
        Event.objects.visible_to(request.user)
        .filter(owner=target, end_time__gte=timezone.now())
        .select_related("owner")
    )
    return render(request, "schedule/event_list.html", {
        "title": f"{target.username}'s schedule", "events": events, "show_owner": False,
    })


@login_required
def event_create(request):
    form = EventForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False)
        event.owner = request.user
        event.save()
        form.save_m2m()
        return redirect("event_detail", pk=event.pk)
    return render(request, "schedule/event_form.html", {"form": form, "heading": "New event"})


@login_required
def event_edit(request, pk):
    event = get_object_or_404(Event, pk=pk, owner=request.user)
    form = EventForm(request.POST or None, instance=event, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("event_detail", pk=event.pk)
    return render(request, "schedule/event_form.html", {"form": form, "heading": "Edit event"})


@login_required
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk, owner=request.user)
    if request.method == "POST":
        event.delete()
        return redirect("my_schedule")
    return render(request, "schedule/event_confirm_delete.html", {"event": event})


@login_required
def event_detail(request, pk):
    event = get_object_or_404(Event.objects.visible_to(request.user).select_related("owner"), pk=pk)

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.event = event
            comment.author = request.user
            comment.save()
        return redirect("event_detail", pk=event.pk)

    comments = list(event.comments.select_related("author"))
    return render(request, "schedule/event_detail.html", {
        "event": event,
        "comments": comments,
        "last_comment_id": comments[-1].id if comments else 0,
        "form": CommentForm(),
    })


@login_required
def comments_since(request, pk):
    """Polled by JavaScript every few seconds for new comments."""
    event = get_object_or_404(Event.objects.visible_to(request.user), pk=pk)
    try:
        after = int(request.GET.get("after", 0))
    except ValueError:
        after = 0
    new = event.comments.filter(id__gt=after).select_related("author")
    return JsonResponse({"comments": [
        {
            "id": c.id,
            "author": c.author.username,
            "text": c.text,
            "created_at": timezone.localtime(c.created_at).strftime("%b %d, %I:%M %p"),
        }
        for c in new
    ]})
