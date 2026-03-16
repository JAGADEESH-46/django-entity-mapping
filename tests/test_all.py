"""
Unit tests for serializers and API views.
Run with: python manage.py test tests
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from vendor.models import Vendor
from product.models import Product
from course.models import Course
from certification.models import Certification
from vendor_product_mapping.models import VendorProductMapping
from product_course_mapping.models import ProductCourseMapping
from course_certification_mapping.models import CourseCertificationMapping


# ─────────────────────────────────────────────
# Helper
# ─────────────────────────────────────────────

def make_vendor(**kwargs):
    defaults = {'name': 'Test Vendor', 'code': 'TV001', 'description': 'desc'}
    defaults.update(kwargs)
    return Vendor.objects.create(**defaults)


def make_product(**kwargs):
    defaults = {'name': 'Test Product', 'code': 'TP001', 'description': 'desc'}
    defaults.update(kwargs)
    return Product.objects.create(**defaults)


def make_course(**kwargs):
    defaults = {'name': 'Test Course', 'code': 'TC001', 'description': 'desc'}
    defaults.update(kwargs)
    return Course.objects.create(**defaults)


def make_certification(**kwargs):
    defaults = {'name': 'Test Cert', 'code': 'CERT01', 'description': 'desc'}
    defaults.update(kwargs)
    return Certification.objects.create(**defaults)


# ─────────────────────────────────────────────
# Vendor Tests
# ─────────────────────────────────────────────

class VendorSerializerTest(TestCase):
    def test_unique_code_validation(self):
        make_vendor(code='UNIQ01')
        from vendor.serializers import VendorSerializer
        s = VendorSerializer(data={'name': 'Another', 'code': 'UNIQ01'})
        self.assertFalse(s.is_valid())
        self.assertIn('code', s.errors)

    def test_blank_name_validation(self):
        from vendor.serializers import VendorSerializer
        s = VendorSerializer(data={'name': '   ', 'code': 'V999'})
        self.assertFalse(s.is_valid())
        self.assertIn('name', s.errors)

    def test_code_uppercased(self):
        from vendor.serializers import VendorSerializer
        s = VendorSerializer(data={'name': 'MyVendor', 'code': 'lowercase'})
        self.assertTrue(s.is_valid(), s.errors)
        self.assertEqual(s.validated_data['code'], 'LOWERCASE')


class VendorAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_create_vendor(self):
        res = self.client.post('/api/vendors/', {'name': 'Alpha', 'code': 'ALPHA'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['data']['name'], 'Alpha')

    def test_list_vendors(self):
        make_vendor(code='V1', name='Vendor 1')
        make_vendor(code='V2', name='Vendor 2')
        res = self.client.get('/api/vendors/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data['data']), 2)

    def test_retrieve_vendor(self):
        v = make_vendor(code='RET01')
        res = self.client.get(f'/api/vendors/{v.pk}/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['data']['code'], 'RET01')

    def test_retrieve_vendor_not_found(self):
        res = self.client.get('/api/vendors/9999/')
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_vendor(self):
        v = make_vendor(code='UPD01')
        res = self.client.put(f'/api/vendors/{v.pk}/', {'name': 'Updated', 'code': 'UPD01'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['data']['name'], 'Updated')

    def test_partial_update_vendor(self):
        v = make_vendor(code='PAT01')
        res = self.client.patch(f'/api/vendors/{v.pk}/', {'name': 'Patched'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['data']['name'], 'Patched')

    def test_delete_vendor(self):
        v = make_vendor(code='DEL01')
        res = self.client.delete(f'/api/vendors/{v.pk}/')
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Vendor.objects.filter(pk=v.pk).exists())

    def test_filter_by_is_active(self):
        make_vendor(code='ACT01', is_active=True)
        make_vendor(code='INA01', is_active=False)
        res = self.client.get('/api/vendors/?is_active=true')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data['data']), 1)
        self.assertEqual(res.data['data'][0]['code'], 'ACT01')

    def test_duplicate_code_rejected(self):
        make_vendor(code='DUP01')
        res = self.client.post('/api/vendors/', {'name': 'Dup', 'code': 'DUP01'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)


# ─────────────────────────────────────────────
# Product Tests
# ─────────────────────────────────────────────

class ProductAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_create_product(self):
        res = self.client.post('/api/products/', {'name': 'Prod A', 'code': 'PRODA'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_filter_products_by_vendor(self):
        v = make_vendor(code='FVEND')
        p1 = make_product(code='FP1', name='P1')
        p2 = make_product(code='FP2', name='P2')
        VendorProductMapping.objects.create(vendor=v, product=p1, primary_mapping=True)
        res = self.client.get(f'/api/products/?vendor_id={v.pk}')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        ids = [item['id'] for item in res.data['data']]
        self.assertIn(p1.pk, ids)
        self.assertNotIn(p2.pk, ids)


# ─────────────────────────────────────────────
# Course Tests
# ─────────────────────────────────────────────

class CourseAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_create_course(self):
        res = self.client.post('/api/courses/', {'name': 'Course A', 'code': 'CA01'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_filter_courses_by_product(self):
        p = make_product(code='CPROD')
        c1 = make_course(code='CC1', name='C1')
        c2 = make_course(code='CC2', name='C2')
        ProductCourseMapping.objects.create(product=p, course=c1, primary_mapping=True)
        res = self.client.get(f'/api/courses/?product_id={p.pk}')
        ids = [item['id'] for item in res.data['data']]
        self.assertIn(c1.pk, ids)
        self.assertNotIn(c2.pk, ids)


# ─────────────────────────────────────────────
# Certification Tests
# ─────────────────────────────────────────────

class CertificationAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_create_certification(self):
        res = self.client.post('/api/certifications/', {'name': 'Cert A', 'code': 'CERTA'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_filter_certifications_by_course(self):
        c = make_course(code='CERTC')
        cert1 = make_certification(code='CF1', name='Cert1')
        cert2 = make_certification(code='CF2', name='Cert2')
        CourseCertificationMapping.objects.create(course=c, certification=cert1, primary_mapping=True)
        res = self.client.get(f'/api/certifications/?course_id={c.pk}')
        ids = [item['id'] for item in res.data['data']]
        self.assertIn(cert1.pk, ids)
        self.assertNotIn(cert2.pk, ids)


# ─────────────────────────────────────────────
# VendorProductMapping Tests
# ─────────────────────────────────────────────

class VendorProductMappingTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.vendor = make_vendor(code='VM_V1')
        self.product = make_product(code='VM_P1')

    def test_create_mapping(self):
        res = self.client.post('/api/vendor-product-mappings/', {
            'vendor': self.vendor.pk,
            'product': self.product.pk,
            'primary_mapping': True
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_duplicate_mapping_rejected(self):
        VendorProductMapping.objects.create(vendor=self.vendor, product=self.product)
        res = self.client.post('/api/vendor-product-mappings/', {
            'vendor': self.vendor.pk,
            'product': self.product.pk,
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_only_one_primary_mapping_per_vendor(self):
        p2 = make_product(code='VM_P2')
        VendorProductMapping.objects.create(vendor=self.vendor, product=self.product, primary_mapping=True)
        res = self.client.post('/api/vendor-product-mappings/', {
            'vendor': self.vendor.pk,
            'product': p2.pk,
            'primary_mapping': True
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filter_by_vendor(self):
        VendorProductMapping.objects.create(vendor=self.vendor, product=self.product)
        res = self.client.get(f'/api/vendor-product-mappings/?vendor_id={self.vendor.pk}')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data['data']), 1)


# ─────────────────────────────────────────────
# ProductCourseMapping Tests
# ─────────────────────────────────────────────

class ProductCourseMappingTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.product = make_product(code='PCM_P1')
        self.course = make_course(code='PCM_C1')

    def test_create_mapping(self):
        res = self.client.post('/api/product-course-mappings/', {
            'product': self.product.pk,
            'course': self.course.pk,
            'primary_mapping': True
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_duplicate_mapping_rejected(self):
        ProductCourseMapping.objects.create(product=self.product, course=self.course)
        res = self.client.post('/api/product-course-mappings/', {
            'product': self.product.pk,
            'course': self.course.pk,
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_only_one_primary_per_product(self):
        c2 = make_course(code='PCM_C2')
        ProductCourseMapping.objects.create(product=self.product, course=self.course, primary_mapping=True)
        res = self.client.post('/api/product-course-mappings/', {
            'product': self.product.pk,
            'course': c2.pk,
            'primary_mapping': True
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)


# ─────────────────────────────────────────────
# CourseCertificationMapping Tests
# ─────────────────────────────────────────────

class CourseCertificationMappingTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.course = make_course(code='CCM_C1')
        self.cert = make_certification(code='CCM_CT1')

    def test_create_mapping(self):
        res = self.client.post('/api/course-certification-mappings/', {
            'course': self.course.pk,
            'certification': self.cert.pk,
            'primary_mapping': True
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_duplicate_mapping_rejected(self):
        CourseCertificationMapping.objects.create(course=self.course, certification=self.cert)
        res = self.client.post('/api/course-certification-mappings/', {
            'course': self.course.pk,
            'certification': self.cert.pk,
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_only_one_primary_per_course(self):
        cert2 = make_certification(code='CCM_CT2')
        CourseCertificationMapping.objects.create(course=self.course, certification=self.cert, primary_mapping=True)
        res = self.client.post('/api/course-certification-mappings/', {
            'course': self.course.pk,
            'certification': cert2.pk,
            'primary_mapping': True
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
