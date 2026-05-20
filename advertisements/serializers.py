from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from rest_framework import serializers

from advertisements.models import (
    Advertisement, AdvertisementStatusChoices, SelectedAds
)


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя"""

    class Meta:
        model = User
        fields = ('id', 'username',
                  'first_name', 'last_name')


class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления"""

    creator = UserSerializer(read_only=True)

    def create(self, validated_data):
        """Метод для создания"""

        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        """Метод для валидации. Вызывается при создании и обновлении"""

        total_open_ads = Advertisement.objects.filter(
            creator=self.context["request"].user,
            status=AdvertisementStatusChoices.OPEN
        ).count()

        if total_open_ads == 10:
            raise ValidationError('У вас уже открыто 10 объявлений - создать новое не получится')

        return data

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator',
                  'status', 'created_at', 'draft')


class SelectedAdsSerializer(serializers.ModelSerializer):
    """Serializer для избранного"""

    class Meta:
        model = SelectedAds
        fields = ('id', 'creator', 'advertisement')
