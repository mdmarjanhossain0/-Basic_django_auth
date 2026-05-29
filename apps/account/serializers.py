from rest_framework import serializers


from apps.account.models import (
    Account,
)


class AccountSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)
    class Meta:
        model = Account
        fields = [
            "email",
            "first_name",
            "last_name",
            "mobile_phone",
            "address",
            "password",
            "is_admin",
            "profile_image",
        ]   
    
    def create(self, validated_data):
        password = validated_data.pop("password")
        user = Account(**validated_data)
        user.set_password(password)
        user.save()
        return user

class AccountDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "mobile_phone",
            "address",
            "is_admin",
            "profile_image",
        ]