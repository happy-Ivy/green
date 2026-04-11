from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()


class LoginForm(forms.Form):
    username = forms.CharField(label="帳號", max_length=150)
    password = forms.CharField(label="密碼", widget=forms.PasswordInput)


class RedeemForm(forms.Form):
    code = forms.CharField(label="交易代碼", max_length=30)

    def clean_code(self):
        return self.cleaned_data["code"].strip().upper()


class CreateTransactionCodeForm(forms.Form):
    customer_id = forms.IntegerField(label="用戶 ID", min_value=1)
    points = forms.IntegerField(label="點數", min_value=1)

    def clean_customer_id(self):
        customer_id = self.cleaned_data["customer_id"]

        if not User.objects.filter(id=customer_id, role="user").exists():
            raise forms.ValidationError("查無此消費者用戶 ID")

        return customer_id


class RegisterForm(forms.Form):
    ROLE_CHOICES = [
        ("user", "消費者"),
        ("merchant", "管理者"),
    ]

    username = forms.CharField(label="帳號", max_length=150)
    email = forms.EmailField(label="電子郵件")
    role = forms.ChoiceField(label="身分", choices=ROLE_CHOICES)
    password1 = forms.CharField(label="密碼", widget=forms.PasswordInput)
    password2 = forms.CharField(label="確認密碼", widget=forms.PasswordInput)

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("此帳號已被使用")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("此電子郵件已被使用")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("兩次輸入的密碼不一致")

        return cleaned_data

    def save(self):
        role = self.cleaned_data["role"]

        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password1"],
            role=role,
        )

        user.is_staff = role == "merchant"
        user.save(update_fields=["is_staff"])

        return user


class UserProfileForm(forms.ModelForm):
    email = forms.EmailField(label="Email", required=False)
    display_name = forms.CharField(label="顯示名稱", max_length=150, required=False)
    phone = forms.CharField(label="電話", max_length=30, required=False)
    address = forms.CharField(label="地址", widget=forms.Textarea, required=False)

    class Meta:
        model = User
        fields = []

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        self.user = user

        if user:
            self.fields["email"].initial = getattr(user, "email", "")
            self.fields["display_name"].initial = getattr(user, "display_name", "") or getattr(user, "username", "")
            self.fields["phone"].initial = getattr(user, "phone", "")
            self.fields["address"].initial = getattr(user, "address", "")

    def save(self, user=None, commit=True):
        target_user = user or self.user

        if target_user:
            target_user.email = self.cleaned_data.get("email", "").strip()
            target_user.display_name = self.cleaned_data.get("display_name", "").strip()
            target_user.phone = self.cleaned_data.get("phone", "").strip()
            target_user.address = self.cleaned_data.get("address", "").strip()

            if commit:
                target_user.save()

        return target_user