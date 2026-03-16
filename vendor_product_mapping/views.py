from rest_framework.views import APIView
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import VendorProductMapping
from .serializers import VendorProductMappingSerializer, VendorProductMappingNestedSerializer
from core.utils import get_object_or_404_response, success_response, error_response


class VendorProductMappingListCreateView(APIView):
    """
    GET  /api/vendor-product-mappings/   - List all mappings
    POST /api/vendor-product-mappings/   - Create a new mapping
    """

    @swagger_auto_schema(
        operation_summary="List Vendor-Product Mappings",
        manual_parameters=[
            openapi.Parameter('vendor_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, required=False,
                              description="Filter by vendor ID"),
            openapi.Parameter('product_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, required=False,
                              description="Filter by product ID"),
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, required=False),
            openapi.Parameter('primary_mapping', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, required=False),
        ],
        responses={200: VendorProductMappingNestedSerializer(many=True)}
    )
    def get(self, request):
        queryset = VendorProductMapping.objects.select_related('vendor', 'product').all()

        vendor_id = request.query_params.get('vendor_id')
        if vendor_id:
            queryset = queryset.filter(vendor_id=vendor_id)

        product_id = request.query_params.get('product_id')
        if product_id:
            queryset = queryset.filter(product_id=product_id)

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        primary_mapping = request.query_params.get('primary_mapping')
        if primary_mapping is not None:
            queryset = queryset.filter(primary_mapping=primary_mapping.lower() == 'true')

        serializer = VendorProductMappingNestedSerializer(queryset, many=True)
        return success_response(serializer.data)

    @swagger_auto_schema(
        operation_summary="Create Vendor-Product Mapping",
        request_body=VendorProductMappingSerializer,
        responses={
            201: VendorProductMappingSerializer,
            400: openapi.Response("Validation Error")
        }
    )
    def post(self, request):
        serializer = VendorProductMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data, status.HTTP_201_CREATED)
        return error_response(serializer.errors)


class VendorProductMappingDetailView(APIView):
    """
    GET    /api/vendor-product-mappings/<id>/
    PUT    /api/vendor-product-mappings/<id>/
    PATCH  /api/vendor-product-mappings/<id>/
    DELETE /api/vendor-product-mappings/<id>/
    """

    def _get_mapping(self, pk):
        return get_object_or_404_response(VendorProductMapping, pk)

    @swagger_auto_schema(
        operation_summary="Retrieve Vendor-Product Mapping",
        responses={200: VendorProductMappingNestedSerializer, 404: openapi.Response("Not Found")}
    )
    def get(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        return success_response(VendorProductMappingNestedSerializer(mapping).data)

    @swagger_auto_schema(
        operation_summary="Update Vendor-Product Mapping (Full)",
        request_body=VendorProductMappingSerializer,
        responses={200: VendorProductMappingSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def put(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        serializer = VendorProductMappingSerializer(mapping, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Partial Update Vendor-Product Mapping",
        request_body=VendorProductMappingSerializer,
        responses={200: VendorProductMappingSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def patch(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        serializer = VendorProductMappingSerializer(mapping, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Delete Vendor-Product Mapping",
        responses={204: openapi.Response("Deleted"), 404: openapi.Response("Not Found")}
    )
    def delete(self, request, pk):
        mapping, err = self._get_mapping(pk)
        if err:
            return err
        mapping.delete()
        return success_response({"detail": "Mapping deleted successfully."}, status.HTTP_204_NO_CONTENT)
