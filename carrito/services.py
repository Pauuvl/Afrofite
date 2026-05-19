# Autor: Viviana Arango Tabares
# Refactor/DIP: David Ballesteros Jaimes

from django.db import transaction
from .repositories.payment_processors import obtener_procesador_pago


class CartService:

    def __init__(self, repo):
        self.repo = repo

    def obtener_carrito_activo(self, user):
        cart, _ = self.repo.get_or_create_cart(user)
        return cart

    def calcular_total(self, cart):
        items = self.repo.get_cart_items(cart)
        return sum(item.product.precio * item.quantity for item in items)

    def agregar_producto(self, user, product_id, quantity=1):
        product = self.repo.get_product(product_id)

        if not product:
            return False, "Producto no encontrado"

        if getattr(product, 'agotado', False):
            return False, f'El producto "{product.nombre}" está agotado.'

        cart = self.obtener_carrito_activo(user)
        item = self.repo.get_cart_item(cart, product)

        cantidad_actual = item.quantity if item else 0

        if cantidad_actual + quantity > product.stock:
            return False, f'Solo hay {product.stock} unidades disponibles.'

        if item:
            item.quantity += quantity
            self.repo.save_item(item)
        else:
            self.repo.create_cart_item(cart, product, quantity)

        return True, "Producto agregado"

    def actualizar_item(self, user, item_id, quantity):
        items = self.repo.get_cart_items(self.obtener_carrito_activo(user))
        item = next((i for i in items if i.id == item_id), None)

        if not item:
            return None

        if quantity > 0:
            item.quantity = quantity
            self.repo.save_item(item)
        else:
            self.repo.delete_item(item)

        return item

    def eliminar_item(self, user, item_id):
        items = self.repo.get_cart_items(self.obtener_carrito_activo(user))
        item = next((i for i in items if i.id == item_id), None)
        if item:
            self.repo.delete_item(item)

    @transaction.atomic
    def procesar_checkout(self, user, metodo_pago):
        cart = self.obtener_carrito_activo(user)
        items = self.repo.get_cart_items(cart)

        if not items:
            raise ValueError("Carrito vacío")

        total = self.calcular_total(cart)

        order = self.repo.create_order(user, total)

        for item in items:
            self.repo.create_order_item(order, item.product, item.quantity)
            self.repo.update_stock(item.product, item.quantity)

        procesador = obtener_procesador_pago(metodo_pago)
        resultado = procesador.procesar(order)

        self.repo.create_payment(order, metodo_pago, resultado)

        cart.is_active = False
        self.repo.save_item(cart)

        return order