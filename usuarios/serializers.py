# Autor: API REST Afrodite
# Archivo NUEVO: usuarios/serializers.py

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import PerfilUsuario


class PerfilUsuarioSerializer(serializers.ModelSerializer):
    tipo_piel_display = serializers.CharField(source='get_tipo_piel_display', read_only=True)

    class Meta:
        model = PerfilUsuario
        fields = [
            'documento_identidad',
            'telefono',
            'tipo_piel',
            'tipo_piel_display',
        ]


class UsuarioSerializer(serializers.ModelSerializer):
    perfil = PerfilUsuarioSerializer(read_only=True)
    nombre_completo = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'nombre_completo',
            'is_active',
            'date_joined',
            'perfil',
        ]

    def get_nombre_completo(self, obj):
        return f'{obj.first_name} {obj.last_name}'.strip() or obj.username
