from django.db import models
from core.utils import MasterEntityModel


class Certification(MasterEntityModel):
    """Master entity representing a Certification."""

    class Meta:
        db_table = 'certification'
        ordering = ['-created_at']
        verbose_name = 'Certification'
        verbose_name_plural = 'Certifications'
