from rest_framework import serializers
from .models import CourseCertificationMapping
from course.serializers import CourseSerializer
from certification.serializers import CertificationSerializer


class CourseCertificationMappingSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseCertificationMapping
        fields = [
            'id', 'course', 'certification',
            'primary_mapping', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        course = attrs.get('course', getattr(self.instance, 'course', None))
        certification = attrs.get('certification', getattr(self.instance, 'certification', None))
        primary_mapping = attrs.get('primary_mapping', getattr(self.instance, 'primary_mapping', False))

        # Duplicate mapping check
        qs = CourseCertificationMapping.objects.filter(course=course, certification=certification)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "A mapping for this course-certification pair already exists."
            )

        # Single primary_mapping per course
        if primary_mapping:
            primary_qs = CourseCertificationMapping.objects.filter(
                course=course, primary_mapping=True
            )
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError(
                    "This course already has a primary certification mapping. "
                    "Only one primary mapping is allowed per course."
                )

        return attrs


class CourseCertificationMappingNestedSerializer(serializers.ModelSerializer):
    """Read-only serializer with nested course and certification details."""
    course = CourseSerializer(read_only=True)
    certification = CertificationSerializer(read_only=True)

    class Meta:
        model = CourseCertificationMapping
        fields = [
            'id', 'course', 'certification',
            'primary_mapping', 'is_active',
            'created_at', 'updated_at'
        ]
