# Autor: API REST Afrodite
# Archivo NUEVO: productos_aliados/views.py
#
# Vista que consume la API externa y muestra los productos aliados
# en la ruta /productos-aliados/

from django.shortcuts import render
from django.conf import settings
from .services import obtener_productos_aliados, obtener_producto_aliado


def productos_aliados_lista(request):
    """
    Vista principal: /productos-aliados/
    Consume la API externa y muestra los productos en una página.
    """
    productos, error = obtener_productos_aliados()

    # Filtrado por categoría (parámetro GET)
    categoria = request.GET.get('categoria', '').strip()
    if categoria and productos:
        productos = [p for p in productos if categoria.lower() in str(p.get('categoria', '')).lower()]

    # Categorías únicas para el filtro del template
    todas_las_categorias = sorted(set(
        p.get('categoria', 'General') for p in productos
    )) if productos else []

    context = {
        'productos': productos,
        'error': error,
        'categoria_activa': categoria,
        'categorias': todas_las_categorias,
        'external_api_url': getattr(settings, 'EXTERNAL_API_URL', ''),
        'total': len(productos),
    }
    return render(request, 'productos_aliados/productos_aliados.html', context)


def producto_aliado_detalle(request, producto_id):
    """
    Vista de detalle: /productos-aliados/<id>/
    """
    producto, error = obtener_producto_aliado(producto_id)

    context = {
        'producto': producto,
        'error': error,
    }
    return render(request, 'productos_aliados/producto_aliado_detalle.html', context)
