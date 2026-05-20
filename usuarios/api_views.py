# Autor: API REST Afrodite
# Archivo NUEVO: usuarios/api_views.py
#
# Endpoints DRF para usuarios de Afrodite.

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework import status

from django.contrib.auth.models import User
from .serializers import UsuarioSerializer


@api_view(['GET'])
@permission_classes([IsAdminUser])
def api_usuarios_list(request):
    """
    GET /api/v1/usuarios/
    Solo accesible por administradores.
    """
    usuarios = User.objects.select_related('perfil').filter(is_active=True).order_by('date_joined')
    serializer = UsuarioSerializer(usuarios, many=True)
    return Response({
        'count': usuarios.count(),
        'usuarios': serializer.data,
    })


@api_view(['GET'])
@permission_classes([IsAdminUser])
def api_usuario_detalle(request, pk):
    """
    GET /api/v1/usuarios/<id>/
    Detalle de un usuario específico (solo admins).
    """
    try:
        usuario = User.objects.select_related('perfil').get(pk=pk)
    except User.DoesNotExist:
        return Response({'error': 'Usuario no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = UsuarioSerializer(usuario)
    return Response(serializer.data)
