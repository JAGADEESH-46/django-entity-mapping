from rest_framework.views import APIView
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Product
from .serializers import ProductSerializer
from core.utils import get_object_or_404_response, success_response, error_response


class ProductListCreateView(APIView):
    """
    GET  /api/products/   - List all products (supports ?is_active, ?vendor_id filters)
    POST /api/products/   - Create a new product
    """

    @swagger_auto_schema(
        operation_summary="List Products",
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, required=False),
            openapi.Parameter(
                'vendor_id', openapi.IN_QUERY,
                description="Filter products mapped to a specific vendor",
                type=openapi.TYPE_INTEGER, required=False
            ),
        ],
        responses={200: ProductSerializer(many=True)}
    )
    def get(self, request):
        queryset = Product.objects.all()

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        vendor_id = request.query_params.get('vendor_id')
        if vendor_id:
            # Filter products via vendor_product_mapping
            queryset = queryset.filter(
                vendorproductmapping__vendor_id=vendor_id,
                vendorproductmapping__is_active=True
            ).distinct()

        serializer = ProductSerializer(queryset, many=True)
        return success_response(serializer.data)

    @swagger_auto_schema(
        operation_summary="Create Product",
        request_body=ProductSerializer,
        responses={201: ProductSerializer, 400: openapi.Response("Validation Error")}
    )
    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data, status.HTTP_201_CREATED)
        return error_response(serializer.errors)


class ProductDetailView(APIView):
    """
    GET    /api/products/<id>/
    PUT    /api/products/<id>/
    PATCH  /api/products/<id>/
    DELETE /api/products/<id>/
    """

    def _get_product(self, pk):
        return get_object_or_404_response(Product, pk)

    @swagger_auto_schema(
        operation_summary="Retrieve Product",
        responses={200: ProductSerializer, 404: openapi.Response("Not Found")}
    )
    def get(self, request, pk):
        product, err = self._get_product(pk)
        if err:
            return err
        return success_response(ProductSerializer(product).data)

    @swagger_auto_schema(
        operation_summary="Update Product (Full)",
        request_body=ProductSerializer,
        responses={200: ProductSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def put(self, request, pk):
        product, err = self._get_product(pk)
        if err:
            return err
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Partial Update Product",
        request_body=ProductSerializer,
        responses={200: ProductSerializer, 400: openapi.Response("Validation Error"), 404: openapi.Response("Not Found")}
    )
    def patch(self, request, pk):
        product, err = self._get_product(pk)
        if err:
            return err
        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return success_response(serializer.data)
        return error_response(serializer.errors)

    @swagger_auto_schema(
        operation_summary="Delete Product",
        responses={204: openapi.Response("Deleted"), 404: openapi.Response("Not Found")}
    )
    def delete(self, request, pk):
        product, err = self._get_product(pk)
        if err:
            return err
        product.delete()
        return success_response({"detail": "Product deleted successfully."}, status.HTTP_204_NO_CONTENT)
