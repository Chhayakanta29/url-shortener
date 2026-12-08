from rest_framework import serializers
from .models import ShortURL

class ShortURLSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShortURL
        fields = ['id','original_url','short_code','created_at','expires_at','click_count']
        read_only_fields = ['id','short_code','created_at','click_count']

    def validate_short_code(self,value):
        if value:
            if not value.replace('-','').replace('_','').isalnum():
                raise serializers.ValidationError(
                    "Short code can only contain letters, numbers, hyphens and underscores.")
            
            if len(value) < 3 or len(value) > 10:
                raise serializers.ValidationError("Short code must be between 3 and 10 characters.")

            if ShortURL.objects.filter(short_code=value).exists():
                raise serializers.ValidationError("This short code is already taken")

        return value

    def validate_expires_at(self, value):
        from django.utils import timezone

        if value and value <= timezone.now():
            raise serializers.ValidationError("Expiration date must be in the future.")
        return value