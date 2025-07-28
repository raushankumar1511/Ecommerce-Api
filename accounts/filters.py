import django_filters

from .models.user import User


class UserFilter(django_filters.FilterSet):
    class Meta:
        model = User
        fields = {
            "username": ["exact"],
            "dob": ["exact", "lt", "gt", "lte", "gte"],
            "gender": ["exact"],
            "email": ["exact"],
        }
