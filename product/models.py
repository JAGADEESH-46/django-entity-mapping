from django.db import models
from core.utils import MasterEntityModel


class Product(MasterEntityModel):
    """Master entity representing a Product."""

    class Meta:
        db_table = 'product'
        ordering = ['-created_at']
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
