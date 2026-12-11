from rest_framework import serializers
from .models import ShortURL, URLClick
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

class ShortURLSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShortURL
        fields = ['id','original_url','short_code','created_at','expires_at','click_count']
        read_only_fields = ['id','created_at','click_count']

    def validate_short_code(self,value):
        if value:
            if not value.replace('-','').replace('_','').isalnum():
                raise serializers.ValidationError(
                    "Short code can only contain letters, numbers, hyphens and underscores.")
            
            if len(value) < 3 or len(value) > 10:
                raise serializers.ValidationError("Short code must be between 3 and 10 characters.")

            queryset = ShortURL.objects.filter(short_code=value)

            if self.instance:
                queryset = queryset.exclude(id=self.instance.id)

            if queryset.exists():
                raise serializers.ValidationError("This short code is already taken")

        return value

    def validate_expires_at(self, value):
        from django.utils import timezone

        if value and value <= timezone.now():
            raise serializers.ValidationError("Expiration date must be in the future.")
        return value

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only = True, required=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ['id','username','email','password']

    def create(self,validated_data):
        user = User.objects.create_user(username=validated_data['username'],email=validated_data['email'],password=validated_data['password'])
        return user

class URLClickSerializer(serializers.ModelSerializer):
    class Meta:
        model = URLClick
        fields = ['clicked_at','referrer','user_agent']
        