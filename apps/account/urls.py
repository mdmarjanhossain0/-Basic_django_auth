from django.urls import path, include
from rest_framework import routers

from apps.account.api import (
    AccountRegistrationView,
    JWTLoginView,
    google_auth_view,
    RefreshTokenView,
    ChangePasswordView,
    ForgotPasswordSendOTPView,
    ForgotPasswordVerifyOTPView,
    ForgotPasswordResetView,
)




router = routers.DefaultRouter()
app_name = "acount_api"


# router.register(r"client", ClientViewSet, basename="client")

urlpatterns = [
    path("", include(router.urls)),
    
    path("account", AccountRegistrationView.as_view(), name="account-register"),
    path("login", JWTLoginView.as_view(), name="jwt-login"),
    path("google_login", google_auth_view, name="google-auth"),
    path("refresh", RefreshTokenView.as_view(), name="jwt-refresh"),
    path("forgot-password/send-otp/", ForgotPasswordSendOTPView.as_view()),
    path("forgot-password/verify-otp/", ForgotPasswordVerifyOTPView.as_view()),
    path("forgot-password/reset-password/", ForgotPasswordResetView.as_view()),

    path("change-password", ChangePasswordView.as_view(), name="change-password"),
]