# Autor: Viviana Arango Tabares y Helen Sanabria
# Refactor/DIP: David Ballesteros

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render, get_object_or_404
from .models import Order, Payment

from .repositories.cart_repository import CartRepository
from .services import CartService
from catalogo.services import CatalogoService


def get_service():
    return CartService(CartRepository())

def get_catalogo_service():
    from catalogo.repositories.django_product_repository  import DjangoProductRepository
    return CatalogoService(DjangoProductRepository())

@login_required
def cart_detail(request):
    service = get_service()

    cart = service.obtener_carrito_activo(request.user)
    items = service.repo.get_cart_items(cart)
    total = service.calcular_total(cart)

    # ✅ Esto se deja simple (no necesita repository)
    products = get_catalogo_service().obtener_productos_todos().order_by('categoria', 'nombre')

    return render(request, 'carrito/cart_detail.html', {
        'cart': cart,
        'items': items,
        'products': products,
        'total': total,
    })

@login_required
def agregar_producto(request):
    service = get_service()

    if request.method == 'POST':
        producto_id = request.POST.get('product_id')
        cantidad = int(request.POST.get('quantity', 1))
        #exito, mensaje = # No se usaran las variables pero si en algun momento quieren usar AJAX simplemente quitemos el comentario
        service.agregar_producto(
            request.user,
            producto_id,
            cantidad
        )

        # AJAX por si en algun momento se quiere hacer una experiencia mas fluida pero dudo que querramos hacer algo con js mas complejo
        # asique por ahora estara baneadito.
        '''
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': exito,
                'message': mensaje
            }, status=200 if exito else 400)
        '''

        return redirect('carrito:cart_detail')

    return JsonResponse({
        'success': False,
        'message': 'Método no permitido.'
    }, status=405)

@login_required
def update_cart_item(request, item_id):
    service = get_service()

    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        service.actualizar_item(request.user, item_id, quantity)

    return redirect('carrito:cart_detail')

@login_required
def remove_cart_item(request, item_id):
    service = get_service()

    if request.method == 'POST':
        service.eliminar_item(request.user, item_id)

    return redirect('carrito:cart_detail')

@login_required
def checkout(request):
    service = get_service()

    cart = service.obtener_carrito_activo(request.user)
    items = service.repo.get_cart_items(cart)
    total = service.calcular_total(cart)

    if not items:
        return redirect('carrito:cart_detail')

    if request.method == 'POST':
        metodo_pago = request.POST.get('method')
        order = service.procesar_checkout(request.user, metodo_pago)

        return redirect('carrito:payment_success', order_id=order.id)

    return render(request, 'carrito/checkout.html', {
        'cart': cart,
        'items': items,
        'total': total,
    })

@login_required
def pago_exitoso(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment = Payment.objects.filter(order=order).first()

    return render(request, 'carrito/payment_success.html', {
        'order': order,
        'payment': payment,
    })