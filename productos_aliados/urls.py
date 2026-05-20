# Autor: API REST Afrodite
# Archivo NUEVO: productos_aliados/urls.py

from django.urls import path
from . import views

app_name = 'productos_aliados'

urlpatterns = [
    path('', views.productos_aliados_lista, name='lista'),
    path('<int:producto_id>/', views.producto_aliado_detalle, name='detalle'),
]
