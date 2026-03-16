from rest_framework.views import APIView
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import ProductCourseMapping
from .serializers import ProductCourseMappingSerializer, ProductCourseMappingNestedSerializer
from core.utils import get_object_or_404_response, success_response, error_response


class ProductCourseMappingListCreateView(APIView):
    """
    GET  /api/product-course-mappings/
    POST /api/product-course-mappings/
    """

    @swagger_auto_schema(
        operation_summary="List Product-Course Mappings",
        manual_parameters=[
            openapi.Parameter('product_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, required=False,
                              description="Filter by product ID"),
            openapi.Parameter('course_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, required=False,
                              description="Filter by course ID"),
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, required=False),
            openapi.Parameter('primary_mapping', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, required=False),
        ],
        responses={200: ProductCourseMappingNestedSerializer(many=True)}
    )
    def get(self, request):
        queryset = ProductCourseMapping.objects.select_related('product', 'course').all()

        product_id = request.query_params.get('product_id')
        if product_id:
            queryset = queryset.filter(product_id=product_id)

        course_id = request.query_params.get('course_id')
        if course_id:
            queryset = queryset.filter(course_id=course_id)

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        primary_mapping = request.query_params.get('primary_mapping')
        if primary_mapping is not None:
            queryset = queryset.filter(primary_mapping=primary_mapping.lower() == 'true')

        serializer = ProductCourseMappingNestedSerializer(queryset, many=True)
        return success_response(serializer.data)

    @swagger_auto_schema(
        operation_summary="Create Product-Course Mapping",
        request_body=ProductCourseMappingSerializer,
        responses={201: ProductCourseMappingSerializer, 400: openapi.Response("Validation Error")}
    )
    def post(self, request):
        serializer = ProductCourseMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data, status.HTTP_201_CREATED)
        return error_response(serializer.errors)


class ProductCourseMappingDetailView(APIView):
    """
    GET    /api/product-course-mappings/<id>/
    PUT    /api/product-course-mappings/<id>/
    PATCH  /api/product-course-mappings/<id>/
    DELETE /api/product-course-mappings/<id>/
    """

    def _get_mapping(self, pk):
        return get_object_or_404_response(ProductCourseMapping, pk)

    @swagger_auto_schema(
        operation_summary="Retrieve Product-Course Mapping",
        responses={200: ProductCourseMappingNestedSerializer, 404: openapi.Response("Not Found")}
    )
    def get(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        return success_response(ProductCourseMappingNestedSerializer(mapping).data)

    @swagger_auto_schema(
        operation_summary="Update Product-Course Mapping (Full)",
        request_body=ProductCourseMappingSerializer,
        responses={200: ProductCourseMappingSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def put(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        serializer = ProductCourseMappingSerializer(mapping, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Partial Update Product-Course Mapping",
        request_body=ProductCourseMappingSerializer,
        responses={200: ProductCourseMappingSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def patch(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        serializer = ProductCourseMappingSerializer(mapping, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Delete Product-Course Mapping",
        responses={204: openapi.Response("Deleted"), 404: openapi.Response("Not Found")}
    )
    def delete(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        mapping.delete()
        return success_response({"detail": "Mapping deleted successfully."}, status.HTTP_204_NO_CONTENT)
