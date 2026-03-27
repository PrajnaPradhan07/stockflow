from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from .models import Product, Inventory, Dealer, Order, OrderItem
from .serializers import (
    ProductSerializer, DealerSerializer, OrderSerializer,
    OrderCreateSerializer, InventorySerializer
)

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class DealerViewSet(viewsets.ModelViewSet):
    queryset = Dealer.objects.all()
    serializer_class = DealerSerializer

class InventoryViewSet(viewsets.ViewSet):
    def list(self, request):
        inventory = Inventory.objects.all()
        serializer = InventorySerializer(inventory, many=True)
        return Response(serializer.data)

    def create(self, request):
        product_id = request.data.get('product')
        quantity = request.data.get('quantity')
        try:
            product = Product.objects.get(id=product_id)
            inventory, created = Inventory.objects.get_or_create(product=product)
            inventory.quantity = int(quantity)
            inventory.save()
            return Response(InventorySerializer(inventory).data, status=201)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=404)

    def update(self, request, pk=None):
        try:
            inventory = Inventory.objects.get(product_id=pk)
            quantity = request.data.get('quantity')
            if quantity is None or int(quantity) < 0:
                return Response({'error': 'Valid quantity required'}, status=400)
            inventory.quantity = int(quantity)
            inventory.save()
            return Response(InventorySerializer(inventory).data)
        except Inventory.DoesNotExist:
            return Response({'error': 'Inventory not found'}, status=404)

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer

    def update(self, request, *args, **kwargs):
        order = self.get_object()
        if order.status != 'draft':
            return Response(
                {'error': 'Only draft orders can be edited'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().update(request, *args, **kwargs)

    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        order = self.get_object()

        # Check valid transition
        if order.status != 'draft':
            return Response(
                {'error': 'Only draft orders can be confirmed'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Stock validation
        errors = []
        for item in order.items.all():
            inventory = item.product.inventory
            if item.quantity > inventory.quantity:
                errors.append(
                    f'Insufficient stock for {item.product.name}. '
                    f'Available: {inventory.quantity}, Requested: {item.quantity}'
                )

        if errors:
            return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)

        # Deduct stock atomically
        with transaction.atomic():
            for item in order.items.all():
                inventory = item.product.inventory
                inventory.quantity -= item.quantity
                inventory.save()
            order.status = 'confirmed'
            order.save()

        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=['post'])
    def deliver(self, request, pk=None):
        order = self.get_object()
        if order.status != 'confirmed':
            return Response(
                {'error': 'Only confirmed orders can be delivered'},
                status=status.HTTP_400_BAD_REQUEST
            )
        order.status = 'delivered'
        order.save()
        return Response(OrderSerializer(order).data)

