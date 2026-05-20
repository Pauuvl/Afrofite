# Autor: Paulina Velasquez Londoño y Helen Sanabria
from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalogo, name='catalogo'),
    path('api/productos/', views.api_productos, name='api_productos'),
]
