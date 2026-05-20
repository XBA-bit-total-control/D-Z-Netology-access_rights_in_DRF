from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework.decorators import action

from django_filters.rest_framework import DjangoFilterBackend

from django.contrib.auth.models import AnonymousUser

from .serializers import AdvertisementSerializer, SelectedAdsSerializer
from .models import Advertisement, SelectedAds
from .filters import AdvertisementFilter
from .permissions import IsOwnerOrAdmin


class AdvertisementViewSet(ModelViewSet):
    """ViewSet для объявлений"""

    queryset = Advertisement.objects.all()
    serializer_class = AdvertisementSerializer
    throttle_classes = [AnonRateThrottle, UserRateThrottle]
    filter_backends = [DjangoFilterBackend]
    filterset_class = AdvertisementFilter

    def get_permissions(self):
        """Получение прав для действий"""
        permissions = []

        if self.action in ["create", "update", "partial_update",
                           "destroy", "favorites"]:
            if self.action in ["create", "update",
                               "partial_update", "destroy"]:
                permissions.append(IsOwnerOrAdmin())
            if self.action == "favorites":
                permissions.append(IsAuthenticated())
            return permissions

        return []

    def list(self, request):
        if request.user.is_staff:
            all_obj = Advertisement.objects.all()
            all_obj = self.filter_queryset(all_obj)
            ser_data = AdvertisementSerializer(all_obj, many=True)

            return Response(ser_data.data, status=200)

        elif isinstance(request.user, AnonymousUser):
            obj = Advertisement.objects.filter(draft=False)
            obj = self.filter_queryset(obj)
            ser_data = AdvertisementSerializer(obj, many=True)

            return Response(ser_data.data, status=200)

        else:
            user_obj = Advertisement.objects.filter(creator=request.user)
            not_user_other_obj = Advertisement.objects.exclude(
                creator=request.user
            ).filter(draft=False)

            user_obj = self.filter_queryset(user_obj)
            not_user_other_obj = self.filter_queryset(not_user_other_obj)

            ser_data_1 = AdvertisementSerializer(user_obj, many=True)
            ser_data_2 = AdvertisementSerializer(not_user_other_obj, many=True)
            ser_data = ser_data_1.data + ser_data_2.data

            return Response(ser_data, status=200)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)

        if request.user.is_staff:
            return Response(serializer.data, status=200)

        elif request.user == instance.creator:
            return Response(serializer.data, status=200)

        else:
            if instance.draft == True:
                return Response(
                    {"message": "The ad is in development and only the author can view it"},
                    status=403
                )
            return Response(serializer.data)

    @action(detail=True, methods=['get', 'post', 'delete'])
    def favorites(self, request, pk):
        if request.method == "GET":
            obj = SelectedAds.objects.filter(creator=request.user)
            if obj:
                ser_data = SelectedAdsSerializer(obj, many=True)
                return Response(ser_data.data, status=200)
            return Response(
                {"message": "It's still empty here"},
                status=200
            )

        if request.method == "POST":
            try:
                advertisement = Advertisement.objects.get(pk=pk)
            except Advertisement.DoesNotExist:
                return Response(
                    {"message": f"The ad number {pk} does not exist"},
                    status=404
                )

            # Здесь уточню - идёт проверка на наличие создаваемой записи
            # и если такая запись уже существует, то отправляется соответсвующий ответ
            # А если записи не найдено выбрасывается исключение, что позволяет
            # продолжить выполнение кода и создать её
            try:
                SelectedAds.objects.get(
                    creator=request.user,
                    advertisement=advertisement
                )
                return Response(
                    {"message": f"The number {pk} ad has already been added to favorites"},
                    status=403
                )
            except SelectedAds.DoesNotExist:
                pass

            if advertisement.creator == request.user:
                return Response(
                    {"message": f"As an author, you cannot add your ad to your favorites"},
                    status=403
                )
            SelectedAds(
                creator=request.user,
                advertisement=advertisement
            ).save()

            return Response(
                {"creator": request.user.pk, "advertisement": int(pk)},
                status=201
            )

        if request.method == "DELETE":
            try:
                obj = SelectedAds.objects.get(
                    creator=request.user,
                    advertisement__pk=pk
                )
            except SelectedAds.DoesNotExist:
                return Response(
                    {"message": f"The ad number {pk} does not exist"},
                    status=404
                )

            if obj.creator == request.user or request.user.is_staff == True:
                obj.delete()
                return Response(status=204)
            else:
                return Response(
                    {"message": f"You do not have the rights to delete this ad."},
                    status=403
                )
