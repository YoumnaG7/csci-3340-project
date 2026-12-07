from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Profile

User = get_user_model()


class SignUpForm(UserCreationForm):
    """Username + password (validated by Django), plus optional profile info."""

    display_name = forms.CharField(
        max_length=60,
        required=False,
        label="Display name",
        help_text="How your name appears to friends. Leave blank to use your username.",
    )
    major = forms.CharField(max_length=100, required=False, label="Major")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs["autocomplete"] = "username"
        self.fields["password1"].widget.attrs["autocomplete"] = "new-password"
        self.fields["password2"].widget.attrs["autocomplete"] = "new-password"
        # Show the optional profile fields after the password fields.
        self.order_fields(["username", "password1", "password2", "display_name", "major"])

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.display_name = self.cleaned_data["display_name"]
            profile.major = self.cleaned_data["major"]
            profile.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["display_name", "major", "bio"]
        labels = {"display_name": "Display name"}
        help_texts = {
            "display_name": "How your name appears to friends. Leave blank to use your username.",
            "bio": "Up to 300 characters.",
        }
        widgets = {"bio": forms.Textarea(attrs={"rows": 4, "maxlength": 300})}


class DeleteAccountForm(forms.Form):
    """Asks for the password so an account can't be deleted by accident
    (or by someone who walks up to an unlocked laptop)."""

    password = forms.CharField(
        label="Confirm your password",
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_password(self):
        password = self.cleaned_data["password"]
        if not self.user.check_password(password):
            raise forms.ValidationError("That password is incorrect.")
        return password
