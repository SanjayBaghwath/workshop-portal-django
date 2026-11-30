from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from .validators import validate_profile_image


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    avatar = models.ImageField(
        upload_to="profiles/",
        blank=True,
        null=True,
        validators=[validate_profile_image],
    )
    department = models.CharField(max_length=120, default="Postgraduate Computer Science")

    def __str__(self):
        return f"{self.user.username}'s Profile"


class Workshop(models.Model):
    title = models.CharField(max_length=200)
    speaker_name = models.CharField(max_length=150)
    speaker_email = models.EmailField()
    session_date = models.DateField()
    duration_hours = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        validators=[MinValueValidator(0.5)],
        help_text="Duration in hours (e.g., 1.5 or 3.0)",
    )
    venue = models.CharField(max_length=150)
    seat_limit = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Must be at least 1 seat",
    )
    description = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="workshops",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["session_date", "-created_at"]

    def clean(self):
        super().clean()
        if self.session_date and self.session_date < timezone.localdate():
            raise ValidationError({"session_date": "Session date cannot be in the past."})
        if self.duration_hours is not None and (
            self.duration_hours <= 0 or self.duration_hours > 12
        ):
            raise ValidationError(
                {"duration_hours": "Workshop duration must be between 0.5 and 12 hours."}
            )

    @property
    def is_upcoming(self):
        return self.session_date >= timezone.localdate()

    def __str__(self):
        return f"{self.title} ({self.session_date})"