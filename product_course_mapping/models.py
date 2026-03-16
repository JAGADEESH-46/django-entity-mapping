from django.db import models
from core.utils import MappingModel
from product.models import Product
from course.models import Course


class ProductCourseMapping(MappingModel):
    """Maps a Product to a Course."""

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='productcoursemapping'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='productcoursemapping'
    )

    class Meta:
        db_table = 'product_course_mapping'
        ordering = ['-created_at']
        verbose_name = 'Product-Course Mapping'
        verbose_name_plural = 'Product-Course Mappings'
        unique_together = [('product', 'course')]

    def __str__(self):
        return f"Product({self.product.code}) → Course({self.course.code})"
