# Autor: API REST Afrodite
# Archivo NUEVO: carrito/serializers.py

from rest_framework import serializers
from .models import Order, OrderItem, Payment
from catalogo.models import Producto


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    producto_nombre = serializers.CharField(source='product_name', read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'producto_nombre',
            'unit_price',
            'quantity',
            'subtotal',
        ]


class PaymentSerializer(serializers.ModelSerializer):
    method_display = serializers.CharField(source='get_method_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id',
            'method',
            'method_display',
            'status',
            'status_display',
            'transaction_id',
            'created_at',
        ]


class OrderSerializer(serializers.ModelSerializer):
    usuario = serializers.CharField(source='user.username', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    items = OrderItemSerializer(many=True, source='orderitem_set', read_only=True)
    pagos = PaymentSerializer(many=True, source='payment_set', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'usuario',
            'total',
            'status',
            'status_display',
            'created_at',
            'items',
            'pagos',
        ]
