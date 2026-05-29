from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from core.model_utils import BaseModel

from django.utils import timezone

from django.db import models, transaction


class MyAccountManager(BaseUserManager):

	def create_user(self, username, email, first_name, last_name, password=None):
		if not email:
			raise ValueError("User must have an email address")

		user = self.model(
		 email=email,
		 first_name=first_name,
		 last_name=last_name,
		 username=username
		)
		user.set_password(password)
		user.save(using=self._db)
		return user

	def create_superuser(self, username, email, first_name, last_name, password):
		if not email:
			raise ValueError("User must have an email address")
		

		user = self.create_user(
		 email=email,
		 first_name=first_name,
		 last_name=last_name,
		 username=f"{last_name}.{first_name}".lower()
		)
		user.set_password(password)
		user.is_admin = True
		user.is_staff = True
		user.is_superuser = True
		user.save(using=self._db)
		return user

class Account(AbstractBaseUser, PermissionsMixin):
	Male = "male"
	FEMALE = "female"
	SEXES = (
		(Male, Male),
		(FEMALE, FEMALE)
	)
	email = models.EmailField(max_length=100, unique=True)
	username = models.CharField(max_length=254, unique=True)
	first_name = models.CharField(max_length=100)
	last_name = models.CharField(max_length=100)
	mobile_phone = models.CharField(max_length=20, blank=True, null=True)
	
	address = models.TextField(null=True, blank=True)

	profile_image = models.ImageField(null=True, blank=True)


	date_joined = models.DateTimeField(auto_now_add=True)
	is_active = models.BooleanField(default=True)
	is_admin = models.BooleanField(default=False)
	is_staff = models.BooleanField(default=False)
	is_superuser = models.BooleanField(default=False)
	groups = models.ManyToManyField('auth.Group',
									related_name='account_groups',
									blank=True)

	user_permissions = models.ManyToManyField(
		'auth.Permission', related_name='account_permissions', blank=True)
	

	objects = MyAccountManager()

	USERNAME_FIELD = 'username'
	REQUIRED_FIELDS = [
		'email',
		'first_name',
		'last_name',
	]


	# @property
	# def username(self):
	# 	return self.email


	def __str__(self):
		return f"{self.email} ({self.pk})"

	def save(self, *args, **kwargs):
		super().save(*args, **kwargs)
