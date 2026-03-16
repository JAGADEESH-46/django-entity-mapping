from django.db import models
from core.utils import MappingModel
from course.models import Course
from certification.models import Certification


class CourseCertificationMapping(MappingModel):
    """Maps a Course to a Certification."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='coursecertificationmapping'
    )
    certification = models.ForeignKey(
        Certification,
        on_delete=models.CASCADE,
        related_name='coursecertificationmapping'
    )

    class Meta:
        db_table = 'course_certification_mapping'
        ordering = ['-created_at']
        verbose_name = 'Course-Certification Mapping'
        verbose_name_plural = 'Course-Certification Mappings'
        unique_together = [('course', 'certification')]

    def __str__(self):
        return f"Course({self.course.code}) → Certification({self.certification.code})"
