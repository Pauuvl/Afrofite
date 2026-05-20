# Autor: API REST Afrodite
# Archivo NUEVO: catalogo/serializers.py

from rest_framework import serializers
from .models import Producto


class ProductoSerializer(serializers.ModelSerializer):
    imagen_url = serializers.SerializerMethodField()
    url_detalle = serializers.SerializerMethodField()
    categoria_display = serializers.CharField(source='get_categoria_display', read_only=True)
    tipo_piel_display = serializers.CharField(source='get_tipo_piel_display', read_only=True)
    agotado = serializers.BooleanField(read_only=True)

    class Meta:
        model = Producto
        fields = [
            'id',
            'nombre',
            'descripcion',
            'precio',
            'categoria',
            'categoria_display',
            'tipo_piel',
            'tipo_piel_display',
            'stock',
            'agotado',
            'imagen_url',
            'url_detalle',
        ]

    def get_imagen_url(self, obj):
        request = self.context.get('request')
        if obj.imagen and request:
            return request.build_absolute_uri(obj.imagen.url)
        if obj.imagen:
            return obj.imagen.url
        return None

    def get_url_detalle(self, obj):
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(f'/catalogo/?producto={obj.id}')
        return f'/catalogo/?producto={obj.id}'
