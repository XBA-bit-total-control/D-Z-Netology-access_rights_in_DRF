from advertisements.models import Advertisement
import django_filters


class AdvertisementFilter(django_filters.FilterSet):
    """Фильтры для объявлений"""

    created_at_before = django_filters.DateFilter(
        field_name="created_at",
        lookup_expr="lt",
        input_formats=["%Y-%m-%d"]
    )
    created_at_after = django_filters.DateFilter(
        field_name="created_at",
        lookup_expr="gt",
        input_formats=["%Y-%m-%d"]
    )

    class Meta:
        model = Advertisement
        fields = ["title", "creator", "created_at", "status",
                  "created_at_before", "created_at_after"]
