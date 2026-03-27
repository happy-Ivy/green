from django import forms
from django.contrib.auth.models import User


class LoginForm(forms.Form):
    username = forms.CharField(label="帳號", max_length=150)
    password = forms.CharField(label="密碼", widget=forms.PasswordInput)


class RedeemForm(forms.Form):
    code = forms.CharField(label="交易代碼", max_length=6)


class CreateTransactionCodeForm(forms.Form):
    points = forms.IntegerField(label="點數", min_value=1)


class RegisterForm(forms.Form):
    username = forms.CharField(label="帳號", max_length=150)
    email = forms.EmailField(label="電子郵件")
    password1 = forms.CharField(label="密碼", widget=forms.PasswordInput)
    password2 = forms.CharField(label="確認密碼", widget=forms.PasswordInput)

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("此帳號已被使用")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"]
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