from django.urls import path

from . import views

urlpatterns = [
    path("", views.my_schedule, name="my_schedule"),
    path("feed/", views.feed, name="feed"),
    path("u/<str:username>/", views.user_schedule, name="user_schedule"),
    path("events/new/", views.event_create, name="event_create"),
    path("events/<int:pk>/", views.event_detail, name="event_detail"),
    path("events/<int:pk>/edit/", views.event_edit, name="event_edit"),
    path("events/<int:pk>/delete/", views.event_delete, name="event_delete"),
    path("events/<int:pk>/comments/", views.comments_since, name="comments_since"),
    
]
