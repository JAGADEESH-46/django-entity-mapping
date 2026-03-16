from rest_framework.views import APIView
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Vendor
from .serializers import VendorSerializer
from core.utils import get_object_or_404_response, success_response, error_response


class VendorListCreateView(APIView):
    """
    GET  /api/vendors/      - List all vendors (supports ?is_active=true/false)
    POST /api/vendors/      - Create a new vendor
    """

    @swagger_auto_schema(
        operation_summary="List Vendors",
        operation_description="Returns a list of all vendors. Filter by `is_active` query param.",
        manual_parameters=[
            openapi.Parameter(
                'is_active', openapi.IN_QUERY,
                description="Filter by active status (true/false)",
                type=openapi.TYPE_BOOLEAN,
                required=False
            ),
        ],
        responses={200: VendorSerializer(many=True)}
    )
    def get(self, request):
        queryset = Vendor.objects.all()
        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        serializer = VendorSerializer(queryset, many=True)
        return success_response(serializer.data)

    @swagger_auto_schema(
        operation_summary="Create Vendor",
        operation_description="Create a new vendor record.",
        request_body=VendorSerializer,
        responses={
            201: VendorSerializer,
            400: openapi.Response("Validation Error")
        }
    )
    def post(self, request):
        serializer = VendorSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data, status.HTTP_201_CREATED)
        return error_response(serializer.errors)


class VendorDetailView(APIView):
    """
    GET    /api/vendors/<id>/  - Retrieve a vendor
    PUT    /api/vendors/<id>/  - Full update
    PATCH  /api/vendors/<id>/  - Partial update
    DELETE /api/vendors/<id>/  - Delete (hard delete)
    """

    def _get_vendor(self, pk):
        return get_object_or_404_response(Vendor, pk)

    @swagger_auto_schema(
        operation_summary="Retrieve Vendor",
        responses={200: VendorSerializer, 404: openapi.Response("Not Found")}
    )
    def get(self, request, pk):
        vendor, err = self._get_vendor(pk)
        if err:
            return err
        serializer = VendorSerializer(vendor)
        return success_response(serializer.data)

    @swagger_auto_schema(
        operation_summary="Update Vendor (Full)",
        request_body=VendorSerializer,
        responses={200: VendorSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def put(self, request, pk):
        vendor, err = self._get_vendor(pk)
        if err:
            return err
        serializer = VendorSerializer(vendor, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Partial Update Vendor",
        request_body=VendorSerializer,
        responses={200: VendorSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def patch(self, request, pk):
        vendor, err = self._get_vendor(pk)
        if err:
            return err
        serializer = VendorSerializer(vendor, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Delete Vendor",
        responses={204: openapi.Response("Deleted"), 404: openapi.Response("Not Found")}
    )
    def delete(self, request, pk):
        vendor, err = self._get_vendor(pk)
        if err:
            return err
        vendor.delete()
        return success_response({"detail": "Vendor deleted successfully."}, status.HTTP_204_NO_CONTENT)
