"""
Management command to seed the database with sample data.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from vendor.models import Vendor
from product.models import Product
from course.models import Course
from certification.models import Certification
from vendor_product_mapping.models import VendorProductMapping
from product_course_mapping.models import ProductCourseMapping
from course_certification_mapping.models import CourseCertificationMapping


class Command(BaseCommand):
    help = 'Seeds the database with sample Vendors, Products, Courses, Certifications, and Mappings.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.MIGRATE_HEADING('🌱 Seeding database...'))

        # ── Vendors ──────────────────────────────────────────────
        vendors_data = [
            {'name': 'TechCorp', 'code': 'TECHCORP', 'description': 'Leading technology vendor'},
            {'name': 'EduSoft', 'code': 'EDUSOFT', 'description': 'Educational software provider'},
            {'name': 'CloudBase', 'code': 'CLOUDBASE', 'description': 'Cloud solutions vendor'},
        ]
        vendors = {}
        for data in vendors_data:
            obj, created = Vendor.objects.get_or_create(code=data['code'], defaults=data)
            vendors[data['code']] = obj
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  Vendor [{status}]: {obj.name}')

        # ── Products ─────────────────────────────────────────────
        products_data = [
            {'name': 'Python Basics', 'code': 'PYBASIC', 'description': 'Introduction to Python programming'},
            {'name': 'Django Framework', 'code': 'DJANGO', 'description': 'Web development with Django'},
            {'name': 'Cloud Essentials', 'code': 'CLOUDESS', 'description': 'Fundamentals of cloud computing'},
            {'name': 'Data Science 101', 'code': 'DS101', 'description': 'Intro to data science concepts'},
        ]
        products = {}
        for data in products_data:
            obj, created = Product.objects.get_or_create(code=data['code'], defaults=data)
            products[data['code']] = obj
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  Product [{status}]: {obj.name}')

        # ── Courses ──────────────────────────────────────────────
        courses_data = [
            {'name': 'Python for Beginners', 'code': 'PY-BEG', 'description': 'Learn Python from scratch'},
            {'name': 'Advanced Django', 'code': 'DJ-ADV', 'description': 'Deep dive into Django REST'},
            {'name': 'AWS Fundamentals', 'code': 'AWS-FUN', 'description': 'Core AWS services'},
            {'name': 'Machine Learning Basics', 'code': 'ML-BAS', 'description': 'Intro to ML algorithms'},
        ]
        courses = {}
        for data in courses_data:
            obj, created = Course.objects.get_or_create(code=data['code'], defaults=data)
            courses[data['code']] = obj
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  Course [{status}]: {obj.name}')

        # ── Certifications ───────────────────────────────────────
        certs_data = [
            {'name': 'Certified Python Developer', 'code': 'CPD', 'description': 'Python proficiency certificate'},
            {'name': 'Django Professional', 'code': 'DJP', 'description': 'Django expert certification'},
            {'name': 'AWS Certified Cloud Practitioner', 'code': 'AWSCCP', 'description': 'AWS foundational cert'},
            {'name': 'Data Science Professional', 'code': 'DSP', 'description': 'Data science certification'},
        ]
        certs = {}
        for data in certs_data:
            obj, created = Certification.objects.get_or_create(code=data['code'], defaults=data)
            certs[data['code']] = obj
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  Certification [{status}]: {obj.name}')

        # ── Vendor → Product Mappings ────────────────────────────
        self.stdout.write(self.style.MIGRATE_HEADING('\n🔗 Creating Vendor-Product Mappings...'))
        vp_mappings = [
            {'vendor': vendors['TECHCORP'], 'product': products['PYBASIC'], 'primary_mapping': True},
            {'vendor': vendors['TECHCORP'], 'product': products['DJANGO'], 'primary_mapping': False},
            {'vendor': vendors['EDUSOFT'], 'product': products['DS101'], 'primary_mapping': True},
            {'vendor': vendors['CLOUDBASE'], 'product': products['CLOUDESS'], 'primary_mapping': True},
        ]
        for data in vp_mappings:
            obj, created = VendorProductMapping.objects.get_or_create(
                vendor=data['vendor'], product=data['product'],
                defaults={'primary_mapping': data['primary_mapping']}
            )
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  VendorProduct [{status}]: {data["vendor"].code} → {data["product"].code}')

        # ── Product → Course Mappings ────────────────────────────
        self.stdout.write(self.style.MIGRATE_HEADING('\n🔗 Creating Product-Course Mappings...'))
        pc_mappings = [
            {'product': products['PYBASIC'], 'course': courses['PY-BEG'], 'primary_mapping': True},
            {'product': products['DJANGO'], 'course': courses['DJ-ADV'], 'primary_mapping': True},
            {'product': products['CLOUDESS'], 'course': courses['AWS-FUN'], 'primary_mapping': True},
            {'product': products['DS101'], 'course': courses['ML-BAS'], 'primary_mapping': True},
        ]
        for data in pc_mappings:
            obj, created = ProductCourseMapping.objects.get_or_create(
                product=data['product'], course=data['course'],
                defaults={'primary_mapping': data['primary_mapping']}
            )
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  ProductCourse [{status}]: {data["product"].code} → {data["course"].code}')

        # ── Course → Certification Mappings ──────────────────────
        self.stdout.write(self.style.MIGRATE_HEADING('\n🔗 Creating Course-Certification Mappings...'))
        cc_mappings = [
            {'course': courses['PY-BEG'], 'certification': certs['CPD'], 'primary_mapping': True},
            {'course': courses['DJ-ADV'], 'certification': certs['DJP'], 'primary_mapping': True},
            {'course': courses['AWS-FUN'], 'certification': certs['AWSCCP'], 'primary_mapping': True},
            {'course': courses['ML-BAS'], 'certification': certs['DSP'], 'primary_mapping': True},
        ]
        for data in cc_mappings:
            obj, created = CourseCertificationMapping.objects.get_or_create(
                course=data['course'], certification=data['certification'],
                defaults={'primary_mapping': data['primary_mapping']}
            )
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  CourseCert [{status}]: {data["course"].code} → {data["certification"].code}')

        self.stdout.write(self.style.SUCCESS('\n✅ Seeding complete!'))
