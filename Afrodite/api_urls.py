# Autor: API REST Afrodite
# Archivo NUEVO: Afrodite/api_urls.py
#
# Router central de todos los endpoints de la API v1.
# Se incluye en Afrodite/urls.py bajo el prefijo /api/v1/

from django.urls import path
from catalogo.api_views import (
    api_productos_list,
    api_producto_detalle,
    api_categorias,
    api_tipos_piel,
)
from carrito.api_views import (
    api_pedidos_list,
    api_pedido_detalle,
    api_resumen_pedidos,
)
from usuarios.api_views import (
    api_usuarios_list,
    api_usuario_detalle,
)

urlpatterns = [
    # ── PRODUCTOS ───────────────────────────────────────────
    # GET /api/v1/productos/                   → lista (filtros: ?categoria= &tipo_piel=)
    # GET /api/v1/productos/<id>/              → detalle
    path('productos/',           api_productos_list,    name='api-productos-list'),
    path('productos/<int:pk>/',  api_producto_detalle,  name='api-producto-detalle'),

    # ── CATEGORÍAS ──────────────────────────────────────────
    # GET /api/v1/categorias/
    path('categorias/',          api_categorias,        name='api-categorias'),

    # ── TIPOS DE PIEL ───────────────────────────────────────
    # GET /api/v1/tipos-piel/
    path('tipos-piel/',          api_tipos_piel,        name='api-tipos-piel'),

    # ── PEDIDOS (solo admins) ────────────────────────────────
    # GET /api/v1/pedidos/                     → lista (filtro: ?status=)
    # GET /api/v1/pedidos/<id>/                → detalle
    # GET /api/v1/pedidos/resumen/             → estadísticas
    path('pedidos/',             api_pedidos_list,      name='api-pedidos-list'),
    path('pedidos/resumen/',     api_resumen_pedidos,   name='api-pedidos-resumen'),
    path('pedidos/<int:pk>/',    api_pedido_detalle,    name='api-pedido-detalle'),

    # ── USUARIOS (solo admins) ───────────────────────────────
    # GET /api/v1/usuarios/
    # GET /api/v1/usuarios/<id>/
    path('usuarios/',            api_usuarios_list,     name='api-usuarios-list'),
    path('usuarios/<int:pk>/',   api_usuario_detalle,   name='api-usuario-detalle'),
]
