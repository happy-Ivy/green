from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    User,
    TransactionCode,
    PointLog,
    MerchantStore,
    News,
    Reward,
    UserRewardCoupon,
)


# ========================
# 自訂使用者
# ========================
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        "id",
        "username",
        "display_name",
        "email",
        "role",
        "green_points",
        "is_staff",
        "is_active",
        "created_at",
    )
    list_filter = ("role", "is_staff", "is_active", "created_at")
    search_fields = ("username", "display_name", "email", "phone")
    ordering = ("-id",)
    readonly_fields = ("created_at", "last_login", "date_joined")

    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "自訂欄位",
            {
                "fields": (
                    "role",
                    "display_name",
                    "phone",
                    "green_points",
                    "address",
                    "created_at",
                )
            },
        ),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (
            "自訂欄位",
            {
                "fields": (
                    "role",
                    "display_name",
                    "phone",
                    "green_points",
                    "address",
                )
            },
        ),
    )


# ========================
# 交易代碼
# ========================
@admin.register(TransactionCode)
class TransactionCodeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "code",
        "merchant",
        "customer",
        "points",
        "is_used",
        "created_at",
        "used_at",
    )
    list_filter = ("is_used", "created_at", "merchant")
    search_fields = (
        "code",
        "merchant__username",
        "merchant__display_name",
        "customer__username",
        "customer__display_name",
    )
    readonly_fields = ("created_at", "used_at")
    ordering = ("-created_at",)


# ========================
# 點數紀錄
# ========================
@admin.register(PointLog)
class PointLogAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "merchant",
        "action",
        "points_delta",
        "code",
        "created_at",
    )
    list_filter = ("action", "created_at", "merchant")
    search_fields = (
        "user__username",
        "user__display_name",
        "merchant__username",
        "merchant__display_name",
        "code",
        "description",
    )
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)


# ========================
# 店家
# ========================
@admin.register(MerchantStore)
class MerchantStoreAdmin(admin.ModelAdmin):
    list_display = ("id", "store_name", "merchant_user", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = (
        "store_name",
        "merchant_user__username",
        "merchant_user__display_name",
    )
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)


# ========================
# 最新消息
# ========================
@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "merchant", "is_active", "created_at")
    list_filter = ("is_active", "created_at", "merchant")
    search_fields = (
        "title",
        "content",
        "merchant__username",
        "merchant__display_name",
    )
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)


# ========================
# 優惠
# ========================
@admin.register(Reward)
class RewardAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "merchant_store",
        "points_required",
        "stock",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "created_at")
    search_fields = (
        "title",
        "merchant_store__store_name",
        "merchant_store__merchant_user__username",
        "merchant_store__merchant_user__display_name",
    )
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)


# ========================
# 使用者優惠券
# ========================
@admin.register(UserRewardCoupon)
class UserRewardCouponAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "reward",
        "coupon_code",
        "status",
        "redeemed_at",
        "used_at",
    )
    list_filter = ("status", "redeemed_at", "used_at")
    search_fields = (
        "user__username",
        "user__display_name",
        "coupon_code",
        "reward__title",
    )
    readonly_fields = ("coupon_code", "redeemed_at", "used_at")
    ordering = ("-redeemed_at",)