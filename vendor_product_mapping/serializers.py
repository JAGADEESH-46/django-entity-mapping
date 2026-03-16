from rest_framework import serializers
from .models import VendorProductMapping
from vendor.serializers import VendorSerializer
from product.serializers import ProductSerializer


class VendorProductMappingSerializer(serializers.ModelSerializer):
    """Serializer for creating / updating VendorProductMapping."""

    class Meta:
        model = VendorProductMapping
        fields = [
            'id', 'vendor', 'product',
            'primary_mapping', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        vendor = attrs.get('vendor', getattr(self.instance, 'vendor', None))
        product = attrs.get('product', getattr(self.instance, 'product', None))
        primary_mapping = attrs.get('primary_mapping', getattr(self.instance, 'primary_mapping', False))

        # Duplicate mapping check
        qs = VendorProductMapping.objects.filter(vendor=vendor, product=product)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "A mapping for this vendor-product pair already exists."
            )

        # Single primary_mapping per vendor
        if primary_mapping:
            primary_qs = VendorProductMapping.objects.filter(
                vendor=vendor, primary_mapping=True
            )
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError(
                    "This vendor already has a primary product mapping. "
                    "Only one primary mapping is allowed per vendor."
                )

        return attrs


class VendorProductMappingNestedSerializer(serializers.ModelSerializer):
    """Serializer with nested vendor and product details (read-only)."""
    vendor = VendorSerializer(read_only=True)
    product = ProductSerializer(read_only=True)

    class Meta:
        model = VendorProductMapping
        fields = [
            'id', 'vendor', 'product',
            'primary_mapping', 'is_active',
            'created_at', 'updated_at'
        ]
