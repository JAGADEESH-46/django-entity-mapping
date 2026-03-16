from rest_framework.views import APIView
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Course
from .serializers import CourseSerializer
from core.utils import get_object_or_404_response, success_response, error_response


class CourseListCreateView(APIView):
    """
    GET  /api/courses/   - List all courses (supports ?is_active, ?product_id filters)
    POST /api/courses/   - Create a new course
    """

    @swagger_auto_schema(
        operation_summary="List Courses",
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, required=False),
            openapi.Parameter(
                'product_id', openapi.IN_QUERY,
                description="Filter courses mapped to a specific product",
                type=openapi.TYPE_INTEGER, required=False
            ),
        ],
        responses={200: CourseSerializer(many=True)}
    )
    def get(self, request):
        queryset = Course.objects.all()

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        product_id = request.query_params.get('product_id')
        if product_id:
            queryset = queryset.filter(
                productcoursemapping__product_id=product_id,
                productcoursemapping__is_active=True
            ).distinct()

        serializer = CourseSerializer(queryset, many=True)
        return success_response(serializer.data)

    @swagger_auto_schema(
        operation_summary="Create Course",
        request_body=CourseSerializer,
        responses={201: CourseSerializer, 400: openapi.Response("Validation Error")}
    )
    def post(self, request):
        serializer = CourseSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data, status.HTTP_201_CREATED)
        return error_response(serializer.errors)


class CourseDetailView(APIView):
    """
    GET    /api/courses/<id>/
    PUT    /api/courses/<id>/
    PATCH  /api/courses/<id>/
    DELETE /api/courses/<id>/
    """

    def _get_course(self, pk):
        return get_object_or_404_response(Course, pk)

    @swagger_auto_schema(
        operation_summary="Retrieve Course",
        responses={200: CourseSerializer, 404: openapi.Response("Not Found")}
    )
    def get(self, request, pk):
        course, err = self._get_course(pk)
        if err:
            return err
        return success_response(CourseSerializer(course).data)

    @swagger_auto_schema(
        operation_summary="Update Course (Full)",
        request_body=CourseSerializer,
        responses={200: CourseSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def put(self, request, pk):
        course, err = self._get_course(pk)
        if err:
            return err
        serializer = CourseSerializer(course, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Partial Update Course",
        request_body=CourseSerializer,
        responses={200: CourseSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def patch(self, request, pk):
        course, err = self._get_course(pk)
        if err:
            return err
        serializer = CourseSerializer(course, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Delete Course",
        responses={204: openapi.Response("Deleted"), 404: openapi.Response("Not Found")}
    )
    def delete(self, request, pk):
        course, err = self._get_course(pk)
        if err:
            return err
        course.delete()
        return success_response({"detail": "Course deleted successfully."}, status.HTTP_204_NO_CONTENT)
