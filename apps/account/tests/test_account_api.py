import json
from django.urls import reverse
from django.core.cache import cache
from rest_framework.test import APITestCase
from rest_framework import status

from apps.account.models import Account, Tenant


class AccountAPITests(APITestCase):

    def setUp(self):
        self.tenant = Tenant.objects.create(
            name="Demo Tenant",
            currency="USD",
            timezone="UTC"
        )

        self.user = Account.objects.create_user(
            email="test@example.com",
            username="testuser",
            password="pass1234",
        )
        self.user.tenant = self.tenant
        self.user.save()

    # -----------------------------
    # Registration Test
    # -----------------------------
    def test_account_registration(self):
        url = reverse("acount_api:account-register")
        payload = {
            "tenant": self.tenant.id,
            "email": "newuser@example.com",
            "username": "newuser",
            "password": "pass1234"
        }

        res = self.client.post(url, payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Account.objects.filter(email="newuser@example.com").exists())

    # -----------------------------
    # Login Test
    # -----------------------------
    def test_jwt_login(self):
        url = reverse("acount_api:jwt-login")
        payload = {
            "email": "test@example.com",
            "password": "pass1234"
        }

        res = self.client.post(url, payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    # -----------------------------
    # Change Password
    # -----------------------------
    def test_change_password(self):
        login_url = reverse("acount_api:jwt-login")
        change_url = reverse("acount_api:change-password")

        # Login first
        res = self.client.post(login_url, {
            "email": "test@example.com",
            "password": "pass1234"
        }, format="json")

        access = res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        # Change password
        res = self.client.put(change_url, {
            "old_password": "pass1234",
            "new_password": "newpass999"
        }, format="json")

        self.assertEqual(res.status_code, status.HTTP_200_OK)

        # Login with new password to confirm
        res2 = self.client.post(login_url, {
            "email": "test@example.com",
            "password": "newpass999"
        }, format="json")
        self.assertEqual(res2.status_code, status.HTTP_200_OK)

    # -----------------------------
    # Forgot Password - Send OTP
    # -----------------------------
    def test_forgot_password_send_otp(self):
        url = "/api/account/forgot-password/send-otp/"
        res = self.client.post(url, {"email": "test@example.com"}, format="json")
        self.assertEqual(res.status_code, 200)

        # OTP must exist in cache
        otp = cache.get("fp_otp:test@example.com")
        self.assertIsNotNone(otp)

    # -----------------------------
    # Forgot Password - Verify OTP
    # -----------------------------
    def test_forgot_password_verify_otp(self):
        # Set OTP manually
        cache.set("fp_otp:test@example.com", "123456", timeout=300)

        url = "/api/account/forgot-password/verify-otp/"
        res = self.client.post(url, {
            "email": "test@example.com",
            "otp": "123456"
        })

        self.assertEqual(res.status_code, 200)
        self.assertTrue(cache.get("fp_verified:test@example.com"))

    # -----------------------------
    # Forgot Password - Reset Password
    # -----------------------------
    def test_forgot_password_reset(self):
        # Mark verification
        cache.set("fp_verified:test@example.com", True, timeout=300)

        url = "/api/account/forgot-password/reset-password/"
        payload = {
            "email": "test@example.com",
            "new_password": "reset9999"
        }

        res = self.client.post(url, payload, format="json")
        self.assertEqual(res.status_code, 200)

        # Login using new password
        login_url = reverse("acount_api:jwt-login")
        res2 = self.client.post(login_url, {
            "email": "test@example.com",
            "password": "reset9999"
        })

        self.assertEqual(res2.status_code, 200)
