from rest_framework import serializers
from .models import Product, Inventory, Dealer, Order, OrderItem


class InventorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Inventory
        fields = ['id', 'quantity', 'updated_at']


class ProductSerializer(serializers.ModelSerializer):
    inventory = InventorySerializer(read_only=True)

    class Meta:
        model = Product
        fields = ['id', 'name', 'sku', 'description', 'price', 'inventory', 'created_at', 'updated_at']


class DealerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dealer
        fields = ['id', 'name', 'email', 'phone', 'address', 'created_at']


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'quantity', 'unit_price', 'line_total']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    dealer_name = serializers.CharField(source='dealer.name', read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'order_number', 'dealer', 'dealer_name', 'status', 'total_amount', 'items', 'created_at',
                  'updated_at']


class OrderCreateSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ['dealer', 'items']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        order = Order.objects.create(**validated_data)
        total = 0
        for item_data in items_data:
            item_data['unit_price'] = item_data['product'].price
            item = OrderItem.objects.create(order=order, **item_data)
            total += item.line_total
        order.total_amount = total
        order.save()
        return order