from rest_framework import serializers


class DynamicFieldModelSerializer(serializers.ModelSerializer):
    """Base serializer that dynamically filters fields based on a 'fields' parameter"""

    def __init__(self, *args, **kwargs):
        # Extract the 'fields' parameter from kwargs
        fields = kwargs.pop("fields", None)
        # Call the parent class's __init__ with remaining kwargs
        super().__init__(*args, **kwargs)

        # If fields parameter is provided, filter the serializer's fields
        if fields is not None:
            allowed_fields = set(fields)
            current_fields = set(self.fields)
            # Remove fields that are not in allowed_fields
            for field_name in current_fields - allowed_fields:
                self.fields.pop(field_name, None)
