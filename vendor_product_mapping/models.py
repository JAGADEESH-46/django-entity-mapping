from django.db import models
from core.utils import MappingModel
from vendor.models import Vendor
from product.models import Product


class VendorProductMapping(MappingModel):
    """Maps a Vendor to a Product."""

    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name='vendorproductmapping'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='vendorproductmapping'
    )

    class Meta:
        db_table = 'vendor_product_mapping'
        ordering = ['-created_at']
        verbose_name = 'Vendor-Product Mapping'
        verbose_name_plural = 'Vendor-Product Mappings'
        # Enforce uniqueness at the DB level too
        unique_together = [('vendor', 'product')]

    def __str__(self):
        return f"Vendor({self.vendor.code}) → Product({self.product.code})"
