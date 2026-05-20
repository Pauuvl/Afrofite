# Autor: API REST Afrodite
# Archivo NUEVO: carrito/api_views.py
#
# Endpoints DRF para pedidos y pagos de Afrodite.

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser, AllowAny
from rest_framework.response import Response
from rest_framework import status

from .models import Order, Payment
from .serializers import OrderSerializer, PaymentSerializer


@api_view(['GET'])
@permission_classes([IsAdminUser])
def api_pedidos_list(request):
    """
    GET /api/v1/pedidos/
    Solo accesible por administradores.
    Filtra por ?status=pending|paid|cancelled
    """
    queryset = Order.objects.select_related('user').prefetch_related(
        'orderitem_set', 'payment_set'
    ).order_by('-created_at')

    estado = request.query_params.get('status')
    if estado:
        queryset = queryset.filter(status=estado)

    serializer = OrderSerializer(queryset, many=True)
    return Response({
        'count': queryset.count(),
        'pedidos': serializer.data,
    })


@api_view(['GET'])
@permission_classes([IsAdminUser])
def api_pedido_detalle(request, pk):
    """
    GET /api/v1/pedidos/<id>/
    Detalle completo de un pedido (solo admins).
    """
    try:
        pedido = Order.objects.select_related('user').prefetch_related(
            'orderitem_set', 'payment_set'
        ).get(pk=pk)
    except Order.DoesNotExist:
        return Response({'error': 'Pedido no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = OrderSerializer(pedido)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAdminUser])
def api_resumen_pedidos(request):
    """
    GET /api/v1/pedidos/resumen/
    Resumen estadístico de pedidos (solo admins).
    """
    from django.db.models import Sum, Count

    resumen = {
        'total_pedidos': Order.objects.count(),
        'pendientes': Order.objects.filter(status='pending').count(),
        'pagados': Order.objects.filter(status='paid').count(),
        'cancelados': Order.objects.filter(status='cancelled').count(),
        'ingresos_totales': str(
            Order.objects.filter(status='paid').aggregate(
                total=Sum('total')
            )['total'] or 0
        ),
    }
    return Response(resumen)
