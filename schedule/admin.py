from django.contrib import admin
from .models import Comment, Event

# Register your models here.
#admin.site.register(FriendRequest)
admin.site.register(Event)
admin.site.register(Comment)
