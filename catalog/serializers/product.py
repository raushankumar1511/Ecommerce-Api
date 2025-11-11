from django.db import transaction
from rest_framework import serializers

from utils.base_serializer import DynamicFieldModelSerializer
from utils.validators import normalize_string

from ..models.category import CategoryAttribute
from ..models.product import Brand, Product, ProductAttributeValue, ProductCatalogue
from ..serializers.attribute import AttributeSerializer, AttributeValueSerializer
from ..serializers.category import CategorySerializer


class BrandSerializer(DynamicFieldModelSerializer):
    class Meta:
        model = Brand
        fields = ["id", "name", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_name(self, name):
        name = normalize_string(name)
        if not name:
            raise serializers.ValidationError("Enter a valid brand name.")
        if Brand.objects.filter(name=name, is_deleted=False).exists():
            raise serializers.ValidationError("Brand with this name already exists.")
        return name


class ProductCatalogueCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for the validation of data during creation and updation of product Catalogue.
    - Category of a product catalogue cannot be updated one product_catalogue is created.
    """

    class Meta:
        model = ProductCatalogue
        fields = [
            "id",
            "title",
            "category",
            "brand",
            "description",
            "metadata",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        request = self.context.get("request")

        if request and request.method in ["PUT", "PATCH"]:
            self.fields["category"].read_only = True

    def validate_category(self, category):
        if category.is_deleted:
            raise serializers.ValidationError("Category not found.")

        if category.has_children():
            raise serializers.ValidationError(
                "Provided Category is not a leaf category, you can only create products under leaf category."
            )
        return category

    def validate_brand(self, brand):
        if brand.is_deleted:
            raise serializers.ValidationError("Brand not found.")
        return brand


class ProductAttributeValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductAttributeValue
        fields = [
            "id",
            "attribute",
            "attribute_value",
        ]
        read_only_fields = ["id"]

    def validate_attribute(self, attribute):
        if attribute.is_deleted:
            raise serializers.ValidationError("Attribute not found.")
        return attribute

    def validate_attribute_value(self, value):
        if value.is_deleted:
            raise serializers.ValidationError("Attribute value not found")
        return value


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    """Product Serializer for validating the product data."""

    attribute_values = ProductAttributeValueSerializer(many=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "product_catalogue",
            "sku",
            "price",
            "stock",
            "metadata",
            "attribute_values",
            "image",
        ]
        read_only_fields = ["id"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        request = self.context.get("request")
        if request and request.method in ["PUT", "PATCH"]:
            # product_catelog and attribute_vlaues cannot be updated once created.
            self.fields["product_catalogue"].read_only = True
            self.fields["attribute_values"].read_only = True

    def validate_sku(self, sku):
        sku = normalize_string(sku)
        if not sku:
            raise serializers.ValidationError(
                "Enter a valid SKU, It should be alphanumeric."
            )
        return sku

    def validate_price(self, price):
        if price <= 0:
            raise serializers.ValidationError("Price must be greater than 0.")
        return price

    def validate(self, data):
        if self.instance:
            return data

        # checks for validating the provided attibute Values.
        product_catalogue = data.get("product_catalogue")
        attribute_values = data.get("attribute_values", [])

        category = product_catalogue.category
        # validate the provided attributes values.
        provided_attr_val_combination, errors = self._validate_attribute_values(
            attribute_values, category
        )
        if errors:
            raise serializers.ValidationError({"attribute_values": errors})

        # Check if product with these attribute values combination already exists
        existing_products = Product.objects.filter(
            product_catalogue=product_catalogue, is_deleted=False
        ).prefetch_related("attribute_values")

        for product in existing_products:
            existing_comb = {
                (av.attribute_id, av.attribute_value_id)
                for av in product.attribute_values.filter(is_deleted=False)
            }
            if existing_comb == provided_attr_val_combination:
                raise serializers.ValidationError(
                    f"A product with the same attribute combination already exists (SKU: {product.sku}) in provided product_catalogue {product_catalogue.id}."
                )
        return data

    def _validate_attribute_values(self, attribute_values, category):
        """
        Validate each provided attribute/value pair.
        Returns provided attribute_value_ids_combination set, and errors.
        """
        cat_attrs = CategoryAttribute.objects.filter(category=category).select_related(
            "attribute"
        )

        # filter out the all the required attributes and allowed attributes for creating a new product
        # in the provided productcatelogue category.
        allowed_attr_ids = {ca.attribute.id for ca in cat_attrs}
        required_attr_ids = {ca.attribute.id for ca in cat_attrs if ca.required}
        attr_id_name_dict = {ca.attribute.id: ca.attribute.name for ca in cat_attrs}

        provided_attr_ids = set()
        provided_attr_val_combination = set()
        errors = []

        for item in attribute_values:
            attr = item.get("attribute")
            attr_val = item.get("attribute_value")

            if attr.id in provided_attr_ids:
                errors.append(
                    f"Attribute {attr.id} ('{attr.name}') is provided more than once."
                )
                continue

            if attr.id not in allowed_attr_ids:
                errors.append(
                    f"Attribute {attr.id} ('{attr.name}') is not allowed for "
                    f"category {category.id} ('{category.name}')."
                )
                continue

            if attr_val.attribute_id != attr.id:
                errors.append(
                    f"Attribute Value {attr_val.id} ('{attr_val.value}') does not belong "
                    f"to Attribute {attr.id} ('{attr.name}')."
                )
                continue

            if attr_val.category_id != category.id:
                errors.append(
                    f"Attribute Value {attr_val.id} ('{attr_val.value}') is not defined "
                    f"for Category {category.id} ('{category.name}')."
                )
                continue

            provided_attr_ids.add(attr.id)
            provided_attr_val_combination.add((attr.id, attr_val.id))

        # Missing required attributes
        missing_ids = required_attr_ids - provided_attr_ids
        if missing_ids:
            missing_required_attributes = [
                f"{attr_id} ('{attr_id_name_dict[attr_id]}')" for attr_id in missing_ids
            ]
            errors.append(
                f"Missing required attributes: {', '.join(missing_required_attributes)}."
            )

        return provided_attr_val_combination, errors

    def create(self, validated_data):
        """Create product with attribute values"""
        attribute_values_data = validated_data.pop("attribute_values", [])

        with transaction.atomic():
            # Create the product
            product = Product.objects.create(**validated_data)

            # Prepare ProductAttributeValue objects
            pav_objects = [
                ProductAttributeValue(
                    product=product,
                    attribute=attr_data["attribute"],
                    attribute_value=attr_data["attribute_value"],
                )
                for attr_data in attribute_values_data
            ]
            # Bulk create them
            ProductAttributeValue.objects.bulk_create(pav_objects)
        return product


# serializers used for List and retrieve of ProductCatalogue and Product.
class ProductAttributeValueSummarySerializer(serializers.ModelSerializer):
    attribute = AttributeSerializer(read_only=True, fields=("id", "name"))
    attribute_value = AttributeValueSerializer(read_only=True, fields=("id", "value"))

    class Meta:
        model = ProductAttributeValue
        fields = ["id", "attribute", "attribute_value"]


class ProductCatalogueBasicSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True, fields=("id", "name"))
    brand = BrandSerializer(read_only=True, fields=("id", "name"))

    class Meta:
        model = ProductCatalogue
        fields = [
            "id",
            "title",
            "category",
            "brand",
        ]


class ProductSerializer(DynamicFieldModelSerializer):
    """Serializer for Product in list Retrieve view"""

    attribute_values = ProductAttributeValueSummarySerializer(many=True, read_only=True)
    product_catalogue = ProductCatalogueBasicSerializer(read_only=True)
    is_in_cart = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            "id", "sku", "price", "stock", "product_catalogue",
            "attribute_values", "image", "metadata", "created_at",
            "is_in_cart",
            )
    
    def get_is_in_cart(self, obj):
        request = self.context.get("request")
        user = getattr(request, "user", None)

        if user and user.is_authenticated:
            return obj.cart_items.filter(cart__user=user).exists()
        return None


class ProductCatalogueListSerializer(serializers.ModelSerializer):
    """Serializer for ProductCatalogue list view - shows all variants/products"""

    category = CategorySerializer(read_only=True, fields=("id", "name"))
    brand = BrandSerializer(read_only=True, fields=("id", "name"))
    products = ProductSerializer(
        many=True,
        read_only=True,
        fields=("id", "sku", "price", "stock", "attribute_values", "image", "is_in_cart"),
    ) # using the nested ProductSerializer by excluding the fields "product_catalogue", "metadata", "created_at".

    class Meta:
        model = ProductCatalogue
        fields = ("id", "title", "category", "brand", "products")


class ProductCatalogueRetrieveSerializer(serializers.ModelSerializer):
    """Serializer for ProductCatalogue retrieve view - shows all variants/products"""

    category = CategorySerializer(read_only=True, fields=("id", "name"))
    brand = BrandSerializer(read_only=True, fields=("id", "name"))
    products = ProductSerializer(
        many=True,
        read_only=True,
        fields=(
            "id", "sku", "price", "stock", "attribute_values", "image",
            "metadata", "created_at", "is_in_cart"),
    ) # using the nested ProductSerializer by excluding the fields "product_catalogue".

    class Meta:
        model = ProductCatalogue
        fields = ("id", "title", "category", "brand", "description", "metadata", "products", "created_at")