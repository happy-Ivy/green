from django.contrib import admin
from django.urls import path
from green_mail_points.core import views


urlpatterns = [
    # ========================
    # Django Admin
    # ========================
    path("admin/", admin.site.urls),

    # ========================
    # 首頁 / 基本
    # ========================
    path("", views.home, name="home"),
    path("rules/", views.rules_view, name="rules"),

    # ========================
    # 登入 / 註冊
    # ========================
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),

    # ========================
    # 使用者 / 商家首頁
    # ========================
    path("user/home/", views.user_home, name="user_home"),
    path("merchant/home/", views.merchant_home, name="merchant_home"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),

    # ========================
    # 交易代碼（加點）
    # ========================
    path("redeem/", views.redeem_view, name="redeem"),
    path("merchant/create/", views.create_tx_code_view, name="create_tx_code"),

    # ========================
    # 優惠系統（重點）
    # ========================
    path("rewards/", views.reward_list, name="reward_list"),
    path("rewards/<int:pk>/", views.reward_detail, name="reward_detail"),
    path("rewards/<int:pk>/redeem/", views.reward_redeem, name="reward_redeem"),

    # ========================
    # 我的優惠券
    # ========================
    path("my-coupons/", views.my_coupons, name="my_coupons"),
    path("my-coupons/<int:pk>/use/", views.coupon_use, name="coupon_use"),
    path("coupon-history/", views.coupon_history, name="coupon_history"),

    # ========================
    # 點數紀錄
    # ========================
    path("points/", views.point_history, name="point_history"),

    # ========================
    # 店家
    # ========================
    path("stores/", views.merchant_list, name="merchant_list"),
    path("stores/<int:pk>/", views.merchant_detail, name="merchant_detail"),

    # ========================
    # 最新消息
    # ========================
    path("news/", views.news_list, name="news_list"),
    path("news/<int:pk>/", views.news_detail, name="news_detail"),
]