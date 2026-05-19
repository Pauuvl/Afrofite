#Autor: David Ballesteros

from .product_repository import ProductRepository
from catalogo.models import Producto


class DjangoProductRepository(ProductRepository):

    def get_by_categoria(self, categoria):
        return Producto.objects.filter(categoria=categoria)

    def get_recomendados(self, tipo_piel, limite=None):
        if not tipo_piel:
            return []

        queryset = Producto.objects.filter(
            tipo_piel__in=[tipo_piel, 'todos']
        )

        return queryset[:limite] if limite else list(queryset)

    def get_disponibles(self):
        return Producto.objects.filter(stock__gt=0)

    def get_all(self):
        return Producto.objects.all()