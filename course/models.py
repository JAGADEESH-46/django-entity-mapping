from django.db import models
from core.utils import MasterEntityModel


class Course(MasterEntityModel):
    """Master entity representing a Course."""

    class Meta:
        db_table = 'course'
        ordering = ['-created_at']
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'
