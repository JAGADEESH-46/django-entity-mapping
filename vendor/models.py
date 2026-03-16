from django.db import models
from core.utils import MasterEntityModel


class Vendor(MasterEntityModel):
    """Master entity representing a Vendor."""

    class Meta:
        db_table = 'vendor'
        ordering = ['-created_at']
        verbose_name = 'Vendor'
        verbose_name_plural = 'Vendors'
