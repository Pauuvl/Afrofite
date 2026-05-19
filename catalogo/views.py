# Autor: Paulina Velasquez Londoño y Helen Sanabria
# Refactor/DIP: David Ballesteros

from django.http import JsonResponse
from django.shortcuts import render

from .services import CatalogoService, obtener_tipo_piel_usuario
from .repositories.django_product_repository import DjangoProductRepository # impl -> implementation of ...


def get_service():
    repo = DjangoProductRepository()
    return CatalogoService(repo)


def index(request):
    service = get_service()

    tipo_piel    = obtener_tipo_piel_usuario(request)
    skincare     = service.obtener_skincare()[:4]
    maquillaje   = service.obtener_maquillaje()[:4]
    recomendados = service.obtener_recomendados(tipo_piel, 4)

    return render(request, 'index.html', {
        'skincare':     skincare,
        'maquillaje':   maquillaje,
        'recomendados': recomendados,
        'tipo_piel':    tipo_piel,
    })


def catalogo(request):
    service = get_service()

    tipo_piel    = obtener_tipo_piel_usuario(request)
    skincare     = service.obtener_skincare()
    maquillaje   = service.obtener_maquillaje()
    recomendados = service.obtener_recomendados_catalogo(tipo_piel)

    return render(request, 'catalogo/catalogo.html', {
        'skincare':     skincare,
        'maquillaje':   maquillaje,
        'recomendados': recomendados,
        'tipo_piel':    tipo_piel,
    })


def api_productos(request):
    service = get_service()

    productos = service.obtener_productos_disponibles()

    data = {
        'count': productos.count(),
        'productos': [
            {
                'id': p.id,
                'nombre': p.nombre,
                'precio': str(p.precio),
                'categoria': p.categoria,
                'tipo_piel': p.tipo_piel,
                'stock': p.stock,
                'descripcion': p.descripcion,
                'imagen_url': p.imagen.url if p.imagen else None,
                'enlace_detalle': f'/catalogo/?producto={p.id}',
            }
            for p in productos
        ],
    }
    return JsonResponse(data, json_dumps_params={'ensure_ascii': False})