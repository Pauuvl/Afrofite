# Autor: David Ballesteros

from django.db.models import Sum
from catalogo.models import Producto
from carrito.models import Order
from contacto.models import MensajeContacto
from .admin_repository import AdminRepository


class DjangoAdminRepository(AdminRepository):

    def contar_pedidos(self):
        return Order.objects.count()

    def calcular_ingresos(self):
        return Order.objects.filter(status='paid') \
            .aggregate(total=Sum('total'))['total'] or 0

    def estadisticas_productos(self):
        total = Producto.objects.count()
        agotados = Producto.objects.filter(stock=0).count()
        return total, agotados

    def contar_mensajes_nuevos(self):
        return MensajeContacto.objects.filter(leido=False).count()

    def pedidos_recientes(self):
        return Order.objects.select_related('user') \
            .order_by('-created_at')[:5]

    def obtener_pedidos(self, estado=None):
        qs = Order.objects.select_related('user') \
            .prefetch_related('orderitem_set__product') \
            .order_by('-created_at')

        if estado:
            qs = qs.filter(status=estado)

        return qs

    def obtener_mensajes(self, solo_nuevos=False):
        qs = MensajeContacto.objects.all()
        if solo_nuevos:
            qs = qs.filter(leido=False)
        return qs