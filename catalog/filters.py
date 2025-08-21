from django_filters import rest_framework as filters

from .models.category import Category
from .models.product import ProductCatalogue


class ProductCatelogueFilter(filters.FilterSet):
    category = filters.UUIDFilter(method="filter_by_category")

    class Meta:
        model = ProductCatalogue
        fields = ["category", "brand"]

    def filter_by_category(self, queryset, name, value):
        try:
            category = Category.objects.get(id=value, is_deleted=False)
        except Category.DoesNotExist:
            return queryset.none()

        if not category.children.filter(is_deleted=False).exists():
            return queryset.filter(category=category)

        leaf_categories = []

        def collect_leaves(category):
            children = category.children.filter(is_deleted=False)
            if not children.exists():
                leaf_categories.append(category.id)
            else:
                for child in children:
                    collect_leaves(child)

        collect_leaves(category)
        return queryset.filter(category__in=leaf_categories)
