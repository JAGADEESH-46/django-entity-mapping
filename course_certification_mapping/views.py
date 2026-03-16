from rest_framework.views import APIView
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import CourseCertificationMapping
from .serializers import CourseCertificationMappingSerializer, CourseCertificationMappingNestedSerializer
from core.utils import get_object_or_404_response, success_response, error_response


class CourseCertificationMappingListCreateView(APIView):
    """
    GET  /api/course-certification-mappings/
    POST /api/course-certification-mappings/
    """

    @swagger_auto_schema(
        operation_summary="List Course-Certification Mappings",
        manual_parameters=[
            openapi.Parameter('course_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, required=False,
                              description="Filter by course ID"),
            openapi.Parameter('certification_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, required=False,
                              description="Filter by certification ID"),
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, required=False),
            openapi.Parameter('primary_mapping', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, required=False),
        ],
        responses={200: CourseCertificationMappingNestedSerializer(many=True)}
    )
    def get(self, request):
        queryset = CourseCertificationMapping.objects.select_related('course', 'certification').all()

        course_id = request.query_params.get('course_id')
        if course_id:
            queryset = queryset.filter(course_id=course_id)

        certification_id = request.query_params.get('certification_id')
        if certification_id:
            queryset = queryset.filter(certification_id=certification_id)

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        primary_mapping = request.query_params.get('primary_mapping')
        if primary_mapping is not None:
            queryset = queryset.filter(primary_mapping=primary_mapping.lower() == 'true')

        serializer = CourseCertificationMappingNestedSerializer(queryset, many=True)
        return success_response(serializer.data)

    @swagger_auto_schema(
        operation_summary="Create Course-Certification Mapping",
        request_body=CourseCertificationMappingSerializer,
        responses={201: CourseCertificationMappingSerializer, 400: openapi.Response("Validation Error")}
    )
    def post(self, request):
        serializer = CourseCertificationMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data, status.HTTP_201_CREATED)
        return error_response(serializer.errors)


class CourseCertificationMappingDetailView(APIView):
    """
    GET    /api/course-certification-mappings/<id>/
    PUT    /api/course-certification-mappings/<id>/
    PATCH  /api/course-certification-mappings/<id>/
    DELETE /api/course-certification-mappings/<id>/
    """

    def _get_mapping(self, pk):
        return get_object_or_404_response(CourseCertificationMapping, pk)

    @swagger_auto_schema(
        operation_summary="Retrieve Course-Certification Mapping",
        responses={200: CourseCertificationMappingNestedSerializer, 404: openapi.Response("Not Found")}
    )
    def get(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        return success_response(CourseCertificationMappingNestedSerializer(mapping).data)

    @swagger_auto_schema(
        operation_summary="Update Course-Certification Mapping (Full)",
        request_body=CourseCertificationMappingSerializer,
        responses={200: CourseCertificationMappingSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def put(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        serializer = CourseCertificationMappingSerializer(mapping, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Partial Update Course-Certification Mapping",
        request_body=CourseCertificationMappingSerializer,
        responses={200: CourseCertificationMappingSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def patch(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        serializer = CourseCertificationMappingSerializer(mapping, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Delete Course-Certification Mapping",
        responses={204: openapi.Response("Deleted"), 404: openapi.Response("Not Found")}
    )
    def delete(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        mapping.delete()
        return success_response({"detail": "Mapping deleted successfully."}, status.HTTP_204_NO_CONTENT)
