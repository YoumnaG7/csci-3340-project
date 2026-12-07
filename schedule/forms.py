from django import forms
from django.contrib.auth import get_user_model

#from friends.models import friend_ids

from .models import Comment, Event

User = get_user_model()
DT_FORMAT = "%Y-%m-%dT%H:%M"


class EventForm(forms.ModelForm):
    start_time = forms.DateTimeField(
        input_formats=[DT_FORMAT],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DT_FORMAT),
    )
    end_time = forms.DateTimeField(
        input_formats=[DT_FORMAT],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DT_FORMAT),
    )

    class Meta:
        model = Event
        fields = ["title", "description", "location", "start_time", "end_time", "visibility", "shared_with"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "shared_with": forms.CheckboxSelectMultiple,
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        # You can only share with your own accepted friends.
   #     self.fields["shared_with"].queryset = User.objects.filter(id__in=friend_ids(user)) if user else User.objects.none()
        self.fields["shared_with"].help_text = "Only used when visibility is 'Selected friends'."

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("start_time"), cleaned.get("end_time")
        if start and end and end <= start:
            self.add_error("end_time", "End time must be after the start time.")
        return cleaned


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 2, "placeholder": "Add a comment..."})}
        labels = {"text": ""}
