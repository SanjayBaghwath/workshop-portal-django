from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile, Workshop


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    department = forms.CharField(max_length=120, required=True)
    avatar = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ["username", "email", "department", "avatar", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update({"required": True})
        self.fields["avatar"].widget.attrs.update(
            {"accept": ".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"}
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                department=self.cleaned_data["department"],
                avatar=self.cleaned_data.get("avatar"),
            )
        return user


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["department", "avatar"]
        widgets = {
            "department": forms.TextInput(attrs={"required": True}),
            "avatar": forms.FileInput(
                attrs={"accept": ".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"}
            ),
        }


class WorkshopForm(forms.ModelForm):
    class Meta:
        model = Workshop
        fields = [
            "title",
            "speaker_name",
            "speaker_email",
            "session_date",
            "duration_hours",
            "venue",
            "seat_limit",
            "description",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={"required": True, "placeholder": "e.g., Intro to Docker"}
            ),
            "speaker_name": forms.TextInput(attrs={"required": True}),
            "speaker_email": forms.EmailInput(attrs={"required": True}),
            "session_date": forms.DateInput(attrs={"type": "date", "required": True}),
            "duration_hours": forms.NumberInput(
                attrs={"step": "0.5", "min": "0.5", "max": "12", "required": True}
            ),
            "venue": forms.TextInput(attrs={"required": True}),
            "seat_limit": forms.NumberInput(attrs={"min": "1", "required": True}),
            "description": forms.Textarea(attrs={"rows": 4, "required": True}),
        }

    def clean_seat_limit(self):
        seats = self.cleaned_data.get("seat_limit")
        if seats is None or seats < 1:
            raise forms.ValidationError("Seat capacity must be at least 1.")
        return seats