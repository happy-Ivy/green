from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("user/home/", views.user_home, name="user_home"),
    path("merchant/home/", views.merchant_home, name="merchant_home"),
    path("redeem/", views.redeem_view, name="redeem"),
    path("merchant/create/", views.create_tx_code_view, name="create_tx_code"),
    path("rules/", views.rules_view, name="rules"),
]