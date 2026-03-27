import random
import string

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone

from .forms import LoginForm, RedeemForm, CreateTransactionCodeForm, RegisterForm
from .models import UserProfile, TransactionCode, PointLog
from django.contrib.auth.models import User


def generate_transaction_code(points: int) -> str:
    while True:
        prefix = "".join(random.choices(string.ascii_uppercase, k=3))
        suffix = f"{points:03d}"
        code = f"{prefix}{suffix}"
        if not TransactionCode.objects.filter(code=code).exists():
            return code


def home(request):
    return render(request, "core/home.html")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = LoginForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect("home")
            messages.error(request, "帳號或密碼錯誤")

    return render(request, "core/login.html", {"form": form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RegisterForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            username = form.cleaned_data["username"]
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password1"]

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            UserProfile.objects.create(
                user=user,
                role="user",
                green_points=0
            )

            login(request, user)
            messages.success(request, "註冊成功，歡迎加入 Green Points")
            return redirect("home")

    return render(request, "core/register.html", {"form": form})

@login_required
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def user_home(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    logs = PointLog.objects.filter(user=request.user).order_by("-created_at")[:20]
    return render(request, "core/user_home.html", {
        "profile": profile,
        "logs": logs,
    })


@login_required
def merchant_home(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    codes = TransactionCode.objects.filter(merchant=request.user).order_by("-created_at")[:20]
    return render(request, "core/merchant_home.html", {
        "profile": profile,
        "codes": codes,
    })


@login_required
def redeem_view(request):
    form = RedeemForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            code_input = form.cleaned_data["code"].upper()
            tx_code = TransactionCode.objects.filter(code=code_input).first()

            if not tx_code:
                messages.error(request, "查無此交易代碼")
            elif tx_code.is_used:
                messages.error(request, "此交易代碼已被使用")
            else:
                profile, _ = UserProfile.objects.get_or_create(user=request.user)
                profile.green_points += tx_code.points
                profile.save()

                tx_code.is_used = True
                tx_code.used_at = timezone.now()
                tx_code.used_by_user = request.user
                tx_code.save()

                PointLog.objects.create(
                    user=request.user,
                    merchant=tx_code.merchant,
                    points=tx_code.points,
                    code=tx_code.code,
                )

                messages.success(request, f"兌換成功，獲得 {tx_code.points} 點")
                return redirect("user_home")

    return render(request, "core/redeem.html", {"form": form})


@login_required
def create_tx_code_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if profile.role != "merchant":
        messages.error(request, "只有店家可以建立交易代碼")
        return redirect("home")

    form = CreateTransactionCodeForm(request.POST or None)
    created_code = None

    if request.method == "POST":
        if form.is_valid():
            points = form.cleaned_data["points"]
            code = generate_transaction_code(points)
            TransactionCode.objects.create(
                code=code,
                merchant=request.user,
                points=points,
            )
            created_code = code
            messages.success(request, f"交易代碼建立成功：{code}")

    return render(request, "core/create_tx_code.html", {
        "form": form,
        "created_code": created_code,
    })


def rules_view(request):
    return render(request, "core/rules.html")

def home(request):
    return render(request, "core/home.html", {
        "site_name": "Green Points"
    })