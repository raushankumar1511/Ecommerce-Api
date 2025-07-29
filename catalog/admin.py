from django.contrib import admin

from .models import (
    Attribute,
    AttributeValue,
    Category,
    CategoryAttribute,
    Product,
    ProductAttributeValues,
    ProductBrand,
    ProductCatalogue,
    ProductImage,
)

# Register models in admin
admin.site.register(Category)
admin.site.register(Attribute)
admin.site.register(AttributeValue)
admin.site.register(CategoryAttribute)

admin.site.register(ProductBrand)
admin.site.register(Product)
admin.site.register(ProductCatalogue)
admin.site.register(ProductImage)
admin.site.register(ProductAttributeValues)
