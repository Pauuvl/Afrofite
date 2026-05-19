# Autor: David Ballesteros

from carrito.models import Cart, CartItem, Order, OrderItem, Payment
from catalogo.models import Producto


class CartRepository:

    def get_or_create_cart(self, user):
        return Cart.objects.get_or_create(user=user, is_active=True)

    def get_product(self, product_id):
        return Producto.objects.filter(id=product_id).first()

    def get_cart_items(self, cart):
        return CartItem.objects.filter(cart=cart).select_related('product')

    def get_cart_item(self, cart, product):
        return CartItem.objects.filter(cart=cart, product=product).first()

    def create_cart_item(self, cart, product, quantity):
        return CartItem.objects.create(cart=cart, product=product, quantity=quantity)

    def save_item(self, item):
        item.save()

    def delete_item(self, item):
        item.delete()

    def create_order(self, user, total):
        return Order.objects.create(user=user, total=total, status='paid')

    def create_order_item(self, order, product, quantity):
        return OrderItem.objects.create(
            order=order,
            product=product,
            product_name=product.nombre,
            unit_price=product.precio,
            quantity=quantity
        )

    def update_stock(self, product, quantity):
        product.stock = max(0, product.stock - quantity)
        product.save(update_fields=['stock'])

    def create_payment(self, order, metodo, resultado):
        return Payment.objects.create(
            order=order,
            method=metodo,
            status=resultado['status'],
            transaction_id=resultado['transaction_id'],
            payment_file=resultado.get('payment_file')
        )