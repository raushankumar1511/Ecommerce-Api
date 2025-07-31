from django.contrib import admin

from .models import (
    Attribute,
    AttributeValue,
    Brand,
    Category,
    CategoryAttribute,
    Product,
    ProductAttributeValue,
    ProductCatalogue,
    ProductImage,
)

# Register models in admin
admin.site.register(Category)
admin.site.register(Attribute)
admin.site.register(AttributeValue)
admin.site.register(CategoryAttribute)

admin.site.register(Brand)
admin.site.register(Product)
admin.site.register(ProductCatalogue)
admin.site.register(ProductImage)
admin.site.register(ProductAttributeValue)
