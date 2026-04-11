import random
import string

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    CreateTransactionCodeForm,
    LoginForm,
    RedeemForm,
    RegisterForm,
    UserProfileForm,
)
from .models import (
    MerchantStore,
    News,
    PointLog,
    Reward,
    TransactionCode,
    UserRewardCoupon,
)

User = get_user_model()


def generate_transaction_code() -> str:
    while True:
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        if not TransactionCode.objects.filter(code=code).exists():
            return code


def is_merchant(user) -> bool:
    return user.is_authenticated and user.role == "merchant"


def is_user(user) -> bool:
    return user.is_authenticated and user.role == "user"


def home(request):
    if request.user.is_authenticated:
        if is_merchant(request.user):
            return redirect("merchant_home")
        return redirect("user_home")
    return render(request, "core/home.html")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = LoginForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data["username"],
            password=form.cleaned_data["password"],
        )

        if user is not None:
            login(request, user)
            if is_merchant(user):
                return redirect("merchant_home")
            return redirect("user_home")

        messages.error(request, "帳號或密碼錯誤")

    return render(request, "core/login.html", {"form": form})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RegisterForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()

        # 若商家仍想同步 staff 權限給 admin / 後台用途，可保留
        user.is_staff = user.role == "merchant"
        user.save(update_fields=["is_staff"])

        login(request, user)

        if is_merchant(user):
            return redirect("merchant_home")
        return redirect("user_home")

    return render(request, "core/register.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def user_home(request):
    if not is_user(request.user):
        messages.error(request, "您沒有消費者頁面的權限")
        return redirect("home")

    logs = PointLog.objects.filter(user=request.user).order_by("-created_at")[:20]

    return render(
        request,
        "core/user_home.html",
        {
            "logs": logs,
        },
    )


@login_required
def merchant_home(request):
    if not is_merchant(request.user):
        messages.error(request, "您沒有管理者頁面的權限")
        return redirect("home")

    codes = TransactionCode.objects.filter(
        merchant=request.user
    ).order_by("-created_at")[:20]

    total_points = (
        TransactionCode.objects.filter(
            merchant=request.user,
            is_used=True,
        ).aggregate(total=Sum("points"))["total"]
        or 0
    )

    return render(
        request,
        "core/merchant_home.html",
        {
            "codes": codes,
            "total_points": total_points,
        },
    )


@login_required
def redeem_view(request):
    if not is_user(request.user):
        messages.error(request, "只有消費者可以兌換點數")
        return redirect("home")

    form = RedeemForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        code_input = form.cleaned_data["code"].strip().upper()

        tx_code = TransactionCode.objects.filter(
            code=code_input,
            customer=request.user,
        ).first()

        if not tx_code:
            messages.error(request, "查無此交易代碼或不屬於您")
        elif tx_code.is_used:
            messages.error(request, "此交易代碼已被使用")
        else:
            tx_code.is_used = True
            tx_code.used_at = timezone.now()
            tx_code.save(update_fields=["is_used", "used_at"])

            request.user.green_points += tx_code.points
            request.user.save(update_fields=["green_points"])

            PointLog.objects.create(
                user=request.user,
                merchant=tx_code.merchant,
                transaction_code=tx_code,
                action="code_redeem",
                points_delta=tx_code.points,
                code=tx_code.code,
                description=f"兌換交易代碼 {tx_code.code}",
            )

            messages.success(request, f"兌換成功，獲得 {tx_code.points} 點")
            return redirect("user_home")

    return render(request, "core/redeem.html", {"form": form})


@login_required
def create_tx_code_view(request):
    if not is_merchant(request.user):
        messages.error(request, "只有管理者可以建立交易代碼")
        return redirect("home")

    form = CreateTransactionCodeForm(request.POST or None)
    created_code = None

    if request.method == "POST" and form.is_valid():
        customer = get_object_or_404(User, id=form.cleaned_data["customer_id"], role="user")
        code = generate_transaction_code()

        TransactionCode.objects.create(
            code=code,
            merchant=request.user,
            customer=customer,
            points=form.cleaned_data["points"],
        )

        created_code = code
        messages.success(request, f"交易代碼建立成功：{code}")

    return render(
        request,
        "core/create_tx_code.html",
        {
            "form": form,
            "created_code": created_code,
        },
    )


@login_required
def edit_profile(request):
    form = UserProfileForm(request.POST or None, user=request.user)

    if request.method == "POST" and form.is_valid():
        form.save(user=request.user)
        messages.success(request, "個人資訊已更新")

        if is_merchant(request.user):
            return redirect("merchant_home")
        return redirect("user_home")

    return render(
        request,
        "core/edit_profile.html",
        {
            "form": form,
        },
    )


@login_required
def reward_list(request):
    rewards = Reward.objects.filter(is_active=True, merchant_store__is_active=True)
    return render(request, "core/reward_list.html", {"rewards": rewards})


@login_required
def reward_detail(request, pk):
    reward = get_object_or_404(Reward, id=pk, is_active=True)
    return render(request, "core/reward_detail.html", {"reward": reward})


@login_required
def reward_redeem(request, pk):
    if not is_user(request.user):
        messages.error(request, "只有消費者可以兌換獎勵")
        return redirect("home")

    reward = get_object_or_404(Reward, id=pk, is_active=True, merchant_store__is_active=True)

    if request.user.green_points < reward.points_required:
        messages.error(request, "點數不足")
        return redirect("reward_detail", pk=pk)

    if reward.stock <= 0:
        messages.error(request, "庫存不足")
        return redirect("reward_detail", pk=pk)

    request.user.green_points -= reward.points_required
    request.user.save(update_fields=["green_points"])

    reward.stock -= 1
    reward.save(update_fields=["stock"])

    coupon = UserRewardCoupon.objects.create(
        user=request.user,
        reward=reward,
        status="unused",
    )

    PointLog.objects.create(
        user=request.user,
        merchant=reward.merchant_store.merchant_user,
        reward_coupon=coupon,
        action="reward_redeem",
        points_delta=-reward.points_required,
        code=coupon.coupon_code,
        description=f"兌換獎勵：{reward.title}",
    )

    messages.success(request, f"成功兌換「{reward.title}」")
    return redirect("my_coupons")


@login_required
def my_coupons(request):
    coupons = UserRewardCoupon.objects.filter(user=request.user).order_by("-redeemed_at")
    return render(request, "core/my_coupons.html", {"coupons": coupons})


@login_required
def coupon_use(request, pk):
    if not is_merchant(request.user):
        messages.error(request, "只有管理者可以核銷優惠券")
        return redirect("home")

    coupon = get_object_or_404(UserRewardCoupon, id=pk)

    if coupon.status != "unused":
        messages.error(request, "此優惠券無法使用")
        return redirect("my_coupons")

    coupon.status = "used"
    coupon.used_at = timezone.now()
    coupon.save(update_fields=["status", "used_at"])

    PointLog.objects.create(
        user=coupon.user,
        merchant=request.user,
        reward_coupon=coupon,
        action="reward_use",
        points_delta=0,
        code=coupon.coupon_code,
        description=f"優惠券已使用：{coupon.reward.title}",
    )

    messages.success(request, "優惠券已核銷")
    return redirect("merchant_home")


@login_required
def coupon_history(request):
    coupons = UserRewardCoupon.objects.filter(
        user=request.user,
        status="used",
    ).order_by("-used_at")

    return render(request, "core/coupon_history.html", {"coupons": coupons})


@login_required
def point_history(request):
    logs = PointLog.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "core/point_history.html", {"logs": logs})


@login_required
def merchant_list(request):
    stores = MerchantStore.objects.filter(is_active=True)
    return render(request, "core/merchant_list.html", {"stores": stores})


@login_required
def merchant_detail(request, pk):
    store = get_object_or_404(MerchantStore, id=pk, is_active=True)
    return render(request, "core/merchant_detail.html", {"store": store})


def news_list(request):
    news = News.objects.filter(is_active=True).order_by("-created_at")
    return render(request, "core/news_list.html", {"news": news})


def news_detail(request, pk):
    item = get_object_or_404(News, id=pk, is_active=True)
    return render(request, "core/news_detail.html", {"item": item})


def rules_view(request):
    return render(request, "core/rules.html")