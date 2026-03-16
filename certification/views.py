from rest_framework.views import APIView
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Certification
from .serializers import CertificationSerializer
from core.utils import get_object_or_404_response, success_response, error_response


class CertificationListCreateView(APIView):
    """
    GET  /api/certifications/   - List all certifications (supports ?is_active, ?course_id)
    POST /api/certifications/   - Create a new certification
    """

    @swagger_auto_schema(
        operation_summary="List Certifications",
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, required=False),
            openapi.Parameter(
                'course_id', openapi.IN_QUERY,
                description="Filter certifications mapped to a specific course",
                type=openapi.TYPE_INTEGER, required=False
            ),
        ],
        responses={200: CertificationSerializer(many=True)}
    )
    def get(self, request):
        queryset = Certification.objects.all()

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        course_id = request.query_params.get('course_id')
        if course_id:
            queryset = queryset.filter(
                coursecertificationmapping__course_id=course_id,
                coursecertificationmapping__is_active=True
            ).distinct()

        serializer = CertificationSerializer(queryset, many=True)
        return success_response(serializer.data)

    @swagger_auto_schema(
        operation_summary="Create Certification",
        request_body=CertificationSerializer,
        responses={201: CertificationSerializer, 400: openapi.Response("Validation Error")}
    )
    def post(self, request):
        serializer = CertificationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data, status.HTTP_201_CREATED)
        return error_response(serializer.errors)


class CertificationDetailView(APIView):
    """
    GET    /api/certifications/<id>/
    PUT    /api/certifications/<id>/
    PATCH  /api/certifications/<id>/
    DELETE /api/certifications/<id>/
    """

    def _get_certification(self, pk):
        return get_object_or_404_response(Certification, pk)

    @swagger_auto_schema(
        operation_summary="Retrieve Certification",
        responses={200: CertificationSerializer, 404: openapi.Response("Not Found")}
    )
    def get(self, request, pk):
        cert, err = self._get_certification(pk)
        if err:
            return err
        return success_response(CertificationSerializer(cert).data)

    @swagger_auto_schema(
        operation_summary="Update Certification (Full)",
        request_body=CertificationSerializer,
        responses={200: CertificationSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def put(self, request, pk):
        cert, err = self._get_certification(pk)
        if err:
            return err
        serializer = CertificationSerializer(cert, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Partial Update Certification",
        request_body=CertificationSerializer,
        responses={200: CertificationSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def patch(self, request, pk):
        cert, err = self._get_certification(pk)
        if err:
            return err
        serializer = CertificationSerializer(cert, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Delete Certification",
        responses={204: openapi.Response("Deleted"), 404: openapi.Response("Not Found")}
    )
    def delete(self, request, pk):
        cert, err = self._get_certification(pk)
        if err:
            return err
        cert.delete()
        return success_response({"detail": "Certification deleted successfully."}, status.HTTP_204_NO_CONTENT)
