from django.contrib import admin
from .models import Advertisement, SelectedAds


@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'description',
                    'status', 'creator', 'created_at',
                    'updated_at', 'draft']

    list_filter = ['id', 'title', 'status',
                   'creator', 'created_at',
                   'updated_at', 'draft']


@admin.register(SelectedAds)
class SelectedAdsAdmin(admin.ModelAdmin):
    list_display = ['id', 'creator', 'advertisement']
    list_filter = ['id', 'creator', 'advertisement']
