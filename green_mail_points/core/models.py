from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
import uuid
import random
import string


class User(AbstractUser):
    ROLE_CHOICES = [
        ("user", "User"),
        ("merchant", "Merchant"),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="user")
    display_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    green_points = models.PositiveIntegerField(default=0)
    address = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.display_name or self.username

    class Meta:
        ordering = ["-id"]


class MerchantStore(models.Model):
    merchant_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="store_profile",
        limit_choices_to={"role": "merchant"},
    )
    store_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    google_map_url = models.URLField(blank=True)
    website_url = models.URLField(blank=True)
    image = models.ImageField(upload_to="stores/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.store_name

    class Meta:
        ordering = ["-created_at"]


class News(models.Model):
    merchant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="news_posts",
        limit_choices_to={"role": "merchant"},
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to="news/", blank=True, null=True)
    location = models.CharField(max_length=255, blank=True)
    google_map_url = models.URLField(blank=True)
    start_at = models.DateTimeField(blank=True, null=True)
    end_at = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-created_at"]


class TransactionCode(models.Model):
    code = models.CharField(max_length=30, unique=True)
    merchant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="merchant_codes",
        limit_choices_to={"role": "merchant"},
    )
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="redeemed_transaction_codes",
        limit_choices_to={"role": "user"},
    )
    points = models.PositiveIntegerField()
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(null=True, blank=True)

    @staticmethod
    def generate_code():
        return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))

    def save(self, *args, **kwargs):
        if not self.code:
            while True:
                new_code = self.generate_code()
                if not TransactionCode.objects.filter(code=new_code).exists():
                    self.code = new_code
                    break
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} ({self.points} points)"

    class Meta:
        ordering = ["-created_at"]


class Reward(models.Model):
    merchant_store = models.ForeignKey(
        MerchantStore,
        on_delete=models.CASCADE,
        related_name="rewards",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    points_required = models.PositiveIntegerField()
    image = models.ImageField(upload_to="rewards/", blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    category = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.points_required} points)"

    class Meta:
        ordering = ["-created_at"]


class UserRewardCoupon(models.Model):
    STATUS_CHOICES = [
        ("unused", "Unused"),
        ("used", "Used"),
        ("expired", "Expired"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reward_coupons",
        limit_choices_to={"role": "user"},
    )
    reward = models.ForeignKey(
        Reward,
        on_delete=models.CASCADE,
        related_name="user_coupons",
    )
    coupon_code = models.CharField(max_length=50, unique=True, editable=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="unused")
    redeemed_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.coupon_code:
            self.coupon_code = uuid.uuid4().hex[:12].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} - {self.reward.title} ({self.status})"

    class Meta:
        ordering = ["-redeemed_at"]


class PointLog(models.Model):
    ACTION_CHOICES = [
        ("code_redeem", "Code Redeem"),
        ("reward_redeem", "Reward Redeem"),
        ("reward_use", "Reward Use"),
        ("manual_adjust", "Manual Adjust"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="point_logs",
        limit_choices_to={"role": "user"},
    )
    merchant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="merchant_point_logs",
        limit_choices_to={"role": "merchant"},
    )
    transaction_code = models.ForeignKey(
        TransactionCode,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="logs",
    )
    reward_coupon = models.ForeignKey(
        UserRewardCoupon,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="logs",
    )
    action = models.CharField(max_length=30, choices=ACTION_CHOICES, default="code_redeem")
    points_delta = models.IntegerField()
    code = models.CharField(max_length=50, blank=True)
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        sign = "+" if self.points_delta >= 0 else ""
        return f"{self.user} {sign}{self.points_delta} ({self.action})"

    class Meta:
        ordering = ["-created_at"]