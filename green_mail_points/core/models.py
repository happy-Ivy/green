from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("user", "User"),
        ("merchant", "Merchant"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="user")
    green_points = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class TransactionCode(models.Model):
    code = models.CharField(max_length=6, unique=True)
    merchant = models.ForeignKey(User, on_delete=models.CASCADE, related_name="merchant_codes")
    points = models.IntegerField()
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(null=True, blank=True)
    used_by_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="used_codes"
    )

    def __str__(self):
        return self.code


class PointLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="point_logs")
    merchant = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="merchant_point_logs")
    points = models.IntegerField()
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} +{self.points} ({self.code})"