# Autor: API REST Afrodite
# Archivo NUEVO: catalogo/api_views.py
#
# Endpoints DRF para el catálogo de productos de Afrodite.
# Compatible con Cross-Project Communication (Shared Networks).

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from .models import Producto
from .serializers import ProductoSerializer


@api_view(['GET'])
@permission_classes([AllowAny])
def api_productos_list(request):
    """
    GET /api/v1/productos/
    Retorna todos los productos disponibles (stock > 0).
    Filtra por ?categoria=skincare|maquillaje y/o ?tipo_piel=seca|grasa|...
    """
    queryset = Producto.objects.filter(stock__gt=0)

    categoria = request.query_params.get('categoria')
    tipo_piel = request.query_params.get('tipo_piel')

    if categoria:
        queryset = queryset.filter(categoria=categoria)
    if tipo_piel:
        queryset = queryset.filter(tipo_piel__in=[tipo_piel, 'todos'])

    serializer = ProductoSerializer(queryset, many=True, context={'request': request})
    return Response({
        'count': queryset.count(),
        'productos': serializer.data,
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def api_producto_detalle(request, pk):
    """
    GET /api/v1/productos/<id>/
    Retorna el detalle de un producto específico.
    """
    try:
        producto = Producto.objects.get(pk=pk)
    except Producto.DoesNotExist:
        return Response({'error': 'Producto no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = ProductoSerializer(producto, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_categorias(request):
    """
    GET /api/v1/categorias/
    Retorna las categorías disponibles con conteo de productos.
    """
    categorias = []
    for valor, etiqueta in Producto.CATEGORIAS:
        count = Producto.objects.filter(categoria=valor, stock__gt=0).count()
        categorias.append({
            'valor': valor,
            'etiqueta': etiqueta,
            'total_productos': count,
        })
    return Response({'categorias': categorias})


@api_view(['GET'])
@permission_classes([AllowAny])
def api_tipos_piel(request):
    """
    GET /api/v1/tipos-piel/
    Retorna los tipos de piel disponibles.
    """
    tipos = []
    for valor, etiqueta in Producto.TIPO_PIEL_PRODUCTO:
        count = Producto.objects.filter(tipo_piel=valor).count()
        tipos.append({
            'valor': valor,
            'etiqueta': etiqueta,
            'total_productos': count,
        })
    return Response({'tipos_piel': tipos})
