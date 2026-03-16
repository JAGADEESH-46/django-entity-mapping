from rest_framework import serializers
from .models import ProductCourseMapping
from product.serializers import ProductSerializer
from course.serializers import CourseSerializer


class ProductCourseMappingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCourseMapping
        fields = [
            'id', 'product', 'course',
            'primary_mapping', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        product = attrs.get('product', getattr(self.instance, 'product', None))
        course = attrs.get('course', getattr(self.instance, 'course', None))
        primary_mapping = attrs.get('primary_mapping', getattr(self.instance, 'primary_mapping', False))

        # Duplicate mapping check
        qs = ProductCourseMapping.objects.filter(product=product, course=course)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "A mapping for this product-course pair already exists."
            )

        # Single primary_mapping per product
        if primary_mapping:
            primary_qs = ProductCourseMapping.objects.filter(
                product=product, primary_mapping=True
            )
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError(
                    "This product already has a primary course mapping. "
                    "Only one primary mapping is allowed per product."
                )

        return attrs


class ProductCourseMappingNestedSerializer(serializers.ModelSerializer):
    """Read-only serializer with nested product and course details."""
    product = ProductSerializer(read_only=True)
    course = CourseSerializer(read_only=True)

    class Meta:
        model = ProductCourseMapping
        fields = [
            'id', 'product', 'course',
            'primary_mapping', 'is_active',
            'created_at', 'updated_at'
        ]
