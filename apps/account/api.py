from rest_framework.response import Response
from rest_framework import status, filters
from rest_framework.views import APIView

from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from django.contrib.auth import authenticate
from django.utils.crypto import get_random_string

from rest_framework.decorators import (
	api_view,
	permission_classes,
	action
)

from django_filters.rest_framework import DjangoFilterBackend

import django_filters

from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from django.shortcuts import get_object_or_404

from django.views.decorators.csrf import csrf_exempt
from rest_framework import viewsets
from adrf.viewsets import ViewSet
from asgiref.sync import sync_to_async, async_to_sync

from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from django.core.cache import cache
from django.core.mail import send_mail

from apps.account.models import (
	Account,
)
# from apps.practice.models import PublicChatRoom, PublicRoomChatMessage
from apps.account.serializers import (
	AccountSerializer,
	AccountDetailSerializer,
)
from core.constants import (
	SUCCESS,
	ERROR
)

from core.services.google_auth_service import google_auth

from django.utils import timezone

from apps.account.services.mail_service import (
	send_two_factor_otp
)

class AccountRegistrationView(APIView):
	def get_permissions(self):
		if self.request.method == "POST":
			return [AllowAny()]  # registration is public
		return [IsAuthenticated()]  

	@swagger_auto_schema(
		request_body=AccountSerializer,
		responses={
			201: openapi.Response(
				description="Account created successfully",
				examples={"application/json": {"message": "Account created successfully"}}
			),
			400: openapi.Response(
				description="Validation error",
				examples={"application/json": {"email": ["This field is required."]}}
			),
		},
		operation_description="Register a new account for a tenant"
	)
	def post(self, request):
		serializer = AccountSerializer(data=request.data)
		if serializer.is_valid():
			serializer.save()
			return Response(
				{
					"status": SUCCESS,
					"message": "Account created successfully"
				}, 
				status=status.HTTP_201_CREATED
			)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(
		request_body=AccountSerializer,
		responses={
			200: openapi.Response(
				description="Account updated successfully",
				examples={"application/json": {"message": "Account updated successfully"}}
			),
			400: "Validation error",
			404: "Account not found",
		},
		operation_description="Update the logged-in user's account details"
	)
	def put(self, request):
		user = request.user
		serializer = AccountSerializer(user, data=request.data, partial=False)
		if serializer.is_valid():
			serializer.save()
			return Response({"message": "Account updated successfully"}, status=status.HTTP_200_OK)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(
		request_body=AccountSerializer,
		responses={
			200: openapi.Response(
				description="Account partially updated successfully",
				examples={"application/json": {"message": "Account updated successfully"}}
			),
			400: "Validation error",
		},
		operation_description="Partially update the logged-in user's account details"
	)
	def patch(self, request):
		user = request.user
		serializer = AccountSerializer(user, data=request.data, partial=True)
		if serializer.is_valid():
			serializer.save()
			return Response({"message": "Account updated successfully"}, status=status.HTTP_200_OK)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	def get(self, request):
		user = request.user
		data = AccountDetailSerializer(user).data
		return Response(data, status=status.HTTP_200_OK)


class JWTLoginView(APIView):
	permission_classes = [AllowAny]  # login is public

	@swagger_auto_schema(
		request_body=openapi.Schema(
			type=openapi.TYPE_OBJECT,
			required=["username", "password"],
			properties={
				"username": openapi.Schema(type=openapi.TYPE_STRING, description="User username"),
				"password": openapi.Schema(type=openapi.TYPE_STRING, description="User password"),
			},
		),
		responses={
			200: openapi.Response(
				description="JWT token generated successfully",
				examples={"application/json": {"access": "jwt-access-token", "refresh": "jwt-refresh-token"}}
			),
			401: "Invalid credentials"
		},
		operation_description="Login using  username and password to get JWT tokens"
	)
	def post(self, request):
		username = request.data.get("username")
		password = request.data.get("password")

		if not username or not password:
			return Response({"detail": "Username and password required"}, status=status.HTTP_400_BAD_REQUEST)

		user = authenticate(request, username=username, password=password)
		if user is not None:
			if user.is_two_factor:
				otp = get_random_string(4, "0123456789")
				old_otp = cache.get(f"two_factor_otp:{user.username}")
				if not old_otp:
					cache.set(f"two_factor_otp:{user.username}", otp, timeout=65)
					send_two_factor_otp(user.email, user.first_name, otp)
				else:
					cache.set(f"two_factor_otp:{user.username}", old_otp, timeout=40)

				return Response({
					"status": SUCCESS,
					"is_two_factor": True,
					"message": "Check your email inbox or spam for OTP"
				})
			
			refresh = RefreshToken.for_user(user)
			return Response({
				"status": SUCCESS,
				"message": "Login successful",
				"is_two_factor": False,
				"access": str(refresh.access_token),
				"refresh": str(refresh),
				"user": AccountSerializer(user).data
			})
		return Response({
			"status": ERROR,
			"message": "Invalid credentials",
		}, status=status.HTTP_401_UNAUTHORIZED)
	
	
	@swagger_auto_schema(
		request_body=openapi.Schema(
			type=openapi.TYPE_OBJECT,
			required=["username", "password"],
			properties={
				"username": openapi.Schema(type=openapi.TYPE_STRING, description="User username"),
				"password": openapi.Schema(type=openapi.TYPE_STRING, description="User password"),
			},
		),
		responses={
			200: openapi.Response(
				description="JWT token generated successfully",
				examples={"application/json": {"access": "jwt-access-token", "refresh": "jwt-refresh-token"}}
			),
			401: "Invalid credentials"
		},
		operation_description="Login using  username and password to get JWT tokens"
	)
	def put(self, request):
		username = request.data.get("username")
		otp = request.data.get("otp")

		if not username or not otp:
			return Response({"detail": "Username and otp required"}, status=status.HTTP_400_BAD_REQUEST)

		user = Account.objects.get(username=username)
		if user is not None:
			cache_otp = cache.get(f"two_factor_otp:{user.username}")
			if cache_otp and cache_otp == otp:
				refresh = RefreshToken.for_user(user)
				return Response({
					"status": SUCCESS,
					"message": "Login successful",
					"access": str(refresh.access_token),
					"refresh": str(refresh),
					"user": AccountSerializer(user).data
				})
		return Response({
			"status": ERROR,
			"message": "Invalid credentials",
		}, status=status.HTTP_401_UNAUTHORIZED)
	

@csrf_exempt
@api_view(["POST"])
@permission_classes([])
def google_auth_view(request):
	token = request.data.get("token")
	if not token:
		return Response({"error": "Token not provided","status":False}, status=status.HTTP_400_BAD_REQUEST)

	user = google_auth(token)
	if not user:
		return Response(
			{
				"status": ERROR,
				"error": "Invalid token"
			}, 
			status=status.HTTP_400_BAD_REQUEST
		)
	refresh = RefreshToken.for_user(user)
	return Response(
		{
			"status": SUCCESS,
			"message": "Login successful",
			"access": str(refresh.access_token),
			"refresh": str(refresh),
		},
		status=status.HTTP_200_OK
	)

class RefreshTokenView(APIView):
	permission_classes = [AllowAny]  # public endpoint

	@swagger_auto_schema(
		request_body=openapi.Schema(
			type=openapi.TYPE_OBJECT,
			required=["refresh"],
			properties={
				"refresh": openapi.Schema(type=openapi.TYPE_STRING, description="Refresh token"),
			},
		),
		responses={
			200: openapi.Response(
				description="New access token generated successfully",
				examples={"application/json": {"access": "new-jwt-access-token"}}
			),
			400: "Invalid or expired refresh token"
		},
		operation_description="Use a refresh token to get a new access token"
	)
	def post(self, request):
		refresh_token = request.data.get("refresh")
		if not refresh_token:
			return Response({"detail": "Refresh token required"}, status=status.HTTP_400_BAD_REQUEST)

		try:
			refresh = RefreshToken(refresh_token)
			access_token = str(refresh.access_token)
			return Response({"access": access_token})
		except TokenError:
			return Response({"detail": "Invalid or expired refresh token"}, status=status.HTTP_400_BAD_REQUEST)

class ChangePasswordView(APIView):
	permission_classes = [IsAuthenticated]

	@swagger_auto_schema(
		request_body=openapi.Schema(
			type=openapi.TYPE_OBJECT,
			required=["old_password", "new_password"],
			properties={
				"old_password": openapi.Schema(type=openapi.TYPE_STRING),
				"new_password": openapi.Schema(type=openapi.TYPE_STRING),
			},
		),
		responses={200: "Password changed successfully"},
		operation_description="Change password for logged-in user"
	)
	def put(self, request):
		user = request.user
		old = request.data.get("old_password")
		new = request.data.get("new_password")

		if not user.check_password(old):
			return Response(
				{
					"status": ERROR,
					"detail": "Old password incorrect"
				}, 
				status=400
			)

		user.set_password(new)
		user.save()

		return Response(
			{
				"status": SUCCESS,
				"message": "Password changed successfully"
			},
			status=200
		)
	
class ForgotPasswordSendOTPView(APIView):
	permission_classes = [AllowAny]

	@swagger_auto_schema(
		operation_description="Send OTP to user's email for password reset.",
		request_body=openapi.Schema(
			type=openapi.TYPE_OBJECT,
			required=["email"],
			properties={"email": openapi.Schema(type=openapi.TYPE_STRING)},
		),
		responses={200: "OTP sent", 404: "User not found"},
	)
	def post(self, request):
		email = request.data.get("email")
		if not email:
			return Response({"detail": "Email is required"}, status=400)

		try:
			user = Account.objects.get(email=email)
		except Account.DoesNotExist:
			return Response({"detail": "User not found"}, status=404)

		otp = get_random_string(6, "0123456789")
		print(f"OTP: {otp}")
		cache.set(f"fp_otp:{email}", otp, timeout=300)

		send_mail(
			"Password Reset OTP",
			f"Your OTP is: {otp}",
			"noreply@example.com",
			[email],
			fail_silently=True,
		)
		return Response(
			{
				"status": SUCCESS,
				"message": "OTP sent"
			}, 
			status=200
		)

class ForgotPasswordVerifyOTPView(APIView):
	permission_classes = [AllowAny]

	@swagger_auto_schema(
		operation_description="Verify OTP sent to user's email.",
		request_body=openapi.Schema(
			type=openapi.TYPE_OBJECT,
			required=["email", "otp"],
			properties={
				"email": openapi.Schema(type=openapi.TYPE_STRING),
				"otp": openapi.Schema(type=openapi.TYPE_STRING),
			},
		),
		responses={200: "OTP verified", 400: "Invalid OTP"},
	)
	def post(self, request):
		email = request.data.get("email")
		otp = request.data.get("otp")

		cached = cache.get(f"fp_otp:{email}")
		if cached and cached == otp:
			cache.set(f"fp_verified:{email}", True, 300)
			return Response(
				{
					"status": SUCCESS,
					"message": "OTP verified"
				}, 
				status=200
			)

		return Response({"detail": "Invalid OTP"}, status=400)

class ForgotPasswordResetView(APIView):
	permission_classes = [AllowAny]

	@swagger_auto_schema(
		operation_description="Reset password after OTP verification.",
		request_body=openapi.Schema(
			type=openapi.TYPE_OBJECT,
			required=["email", "new_password"],
			properties={
				"email": openapi.Schema(type=openapi.TYPE_STRING),
				"new_password": openapi.Schema(type=openapi.TYPE_STRING),
			},
		),
		responses={200: "Password reset successful", 400: "OTP not verified"},
	)
	def post(self, request):
		email = request.data.get("email")
		new_password = request.data.get("new_password")

		verified = cache.get(f"fp_verified:{email}")
		if not verified:
			return Response({"detail": "OTP not verified"}, status=400)

		try:
			user = Account.objects.get(email=email)
		except Account.DoesNotExist:
			return Response({"detail": "User not found"}, status=404)

		user.set_password(new_password)
		user.save()

		# Delete OTP data
		cache.delete(f"fp_otp:{email}")
		cache.delete(f"fp_verified:{email}")

		return Response({"message": "Password reset successful"}, status=200)
