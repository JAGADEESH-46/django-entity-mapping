"""
Shared utilities used across all apps.
"""
from django.db import models
from rest_framework.response import Response
from rest_framework import status


# ─────────────────────────────────────────────
# Abstract Base Models
# ─────────────────────────────────────────────

class TimeStampedModel(models.Model):
    """Abstract base model that adds created_at and updated_at fields."""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class MasterEntityModel(TimeStampedModel):
    """
    Abstract base model for all master entities:
    Vendor, Product, Course, Certification.
    """
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True

    def __str__(self):
        return f"{self.name} ({self.code})"


class MappingModel(TimeStampedModel):
    """
    Abstract base model for all mapping entities.
    Concrete models add the FK fields themselves.
    """
    primary_mapping = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True


# ─────────────────────────────────────────────
# Utility Functions
# ─────────────────────────────────────────────

def get_object_or_404_response(model, pk):
    """
    Custom utility to fetch an object by PK.
    Returns (instance, None) on success, or (None, Response) on failure.
    """
    try:
        obj = model.objects.get(pk=pk)
        return obj, None
    except model.DoesNotExist:
        error_response = Response(
            {"detail": f"{model.__name__} with id={pk} does not exist."},
            status=status.HTTP_404_NOT_FOUND
        )
        return None, error_response


def success_response(data, status_code=status.HTTP_200_OK):
    """Wrap data in a standard success envelope."""
    return Response({"success": True, "data": data}, status=status_code)


def error_response(errors, status_code=status.HTTP_400_BAD_REQUEST):
    """Wrap errors in a standard error envelope."""
    return Response({"success": False, "errors": errors}, status=status_code)
