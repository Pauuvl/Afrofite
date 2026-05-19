# Autor: ???
# Refactor/DIP: David Ballesteros

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages

from catalogo.models import Producto
from contacto.models import MensajeContacto
from carrito.models import Order
from .forms import ProductoForm
from .repositories.impl_admin_repository import DjangoAdminRepository
from .services import AdminService
from catalogo.services import CatalogoService


def get_service():
    return AdminService(DjangoAdminRepository())

def get_catalogo_service():
    from catalogo.repositories.django_product_repository  import DjangoProductRepository
    return CatalogoService(DjangoProductRepository())

def admin_required(view_func):
    """Decorator: requiere is_staff."""
    from functools import wraps
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            from django.shortcuts import redirect
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped


@admin_required
def dashboard(request):
    service = get_service()
    data = service.dashboard_data()

    return render(request, 'panel_admin/dashboard.html', data)


@admin_required
def pedidos(request):
    service = get_service()

    estado = request.GET.get('estado', '')
    qs = service.listar_pedidos(estado)

    return render(request, 'panel_admin/pedidos.html', {
        'pedidos': qs,
        'estado_filtro': estado,
    })

@admin_required
def pedido_detalle(request, pk):
    order = get_object_or_404(Order, pk=pk)
    items = order.orderitem_set.select_related('product').all()
    if request.method == 'POST':
        nuevo_estado = request.POST.get('status')
        if nuevo_estado in dict(Order.STATUS_CHOICES):
            order.status = nuevo_estado
            order.save()
            messages.success(request, 'Estado del pedido actualizado.')
        return redirect('panel_admin:pedido_detalle', pk=pk)
    return render(request, 'panel_admin/pedido_detalle.html', {
        'order': order,
        'items': items,
    })

@admin_required
def mensajes(request):
    service = get_service()

    solo_nuevos = request.GET.get('nuevos', '')
    qs = service.listar_mensajes(bool(solo_nuevos))

    return render(request, 'panel_admin/mensajes.html', {
        'mensajes': qs,
        'solo_nuevos': bool(solo_nuevos),
    })


# ── CATÁLOGO ──────────────────────────────────────────────────
@admin_required
def catalogo_lista(request):
    productos = get_catalogo_service().obtener_productos_todos().order_by('categoria', 'nombre')
    return render(request, 'panel_admin/catalogo.html', {'productos': productos})


@admin_required
def producto_nuevo(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado correctamente.')
            return redirect('panel_admin:catalogo')
    else:
        form = ProductoForm()
    return render(request, 'panel_admin/producto_form.html', {
        'form': form, 'titulo': 'Nuevo producto', 'accion': 'Crear'
    })


@admin_required
def producto_editar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado.')
            return redirect('panel_admin:catalogo')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'panel_admin/producto_form.html', {
        'form': form, 'titulo': f'Editar: {producto.nombre}', 'accion': 'Guardar cambios'
    })


@admin_required
def producto_eliminar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        nombre = producto.nombre
        producto.delete()
        messages.success(request, f'"{nombre}" eliminado.')
        return redirect('panel_admin:catalogo')
    return render(request, 'panel_admin/producto_confirmar_eliminar.html', {'producto': producto})


@admin_required
def mensaje_detalle(request, pk):
    msg = get_object_or_404(MensajeContacto, pk=pk)
    if not msg.leido:
        msg.leido = True
        msg.save()
    return render(request, 'panel_admin/mensaje_detalle.html', {'msg': msg})


@admin_required
def mensaje_eliminar(request, pk):
    msg = get_object_or_404(MensajeContacto, pk=pk)
    if request.method == 'POST':
        msg.delete()
        messages.success(request, 'Mensaje eliminado.')
        return redirect('panel_admin:mensajes')
    return redirect('panel_admin:mensajes')
