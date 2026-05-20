# Autor: API REST Afrodite
# Archivo NUEVO: productos_aliados/services.py
#
# Servicio que consume la API externa de otro equipo/proyecto.
# La URL se configura en settings.EXTERNAL_API_URL o con la variable
# de entorno EXTERNAL_API_URL en docker-compose.

import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

TIMEOUT = 8  # segundos


def obtener_productos_aliados():
    """
    Consulta la API externa configurada en EXTERNAL_API_URL.
    Devuelve una lista de productos normalizados o [] si falla.
    """
    base_url = getattr(settings, 'EXTERNAL_API_URL', 'https://jsonplaceholder.typicode.com')
    url = f"{base_url.rstrip('/')}/products"

    try:
        response = requests.get(url, timeout=TIMEOUT)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.ConnectionError:
        logger.warning("API externa no disponible: %s", url)
        return [], "No se pudo conectar con el servicio externo."
    except requests.exceptions.Timeout:
        logger.warning("Timeout al contactar la API externa: %s", url)
        return [], "El servicio externo tardó demasiado en responder."
    except requests.exceptions.HTTPError as e:
        logger.warning("Error HTTP desde la API externa: %s", e)
        return [], f"El servicio externo respondió con error: {e}"
    except Exception as e:
        logger.error("Error inesperado consumiendo API externa: %s", e)
        return [], "Error inesperado al obtener productos aliados."

    # Normalizar: la API externa puede tener distintos campos.
    # Adaptamos al formato interno de Afrodite.
    productos_normalizados = []
    items = data if isinstance(data, list) else data.get('products', data.get('data', []))

    for item in items:
        productos_normalizados.append({
            'id': item.get('id'),
            'nombre': item.get('title') or item.get('nombre') or item.get('name', 'Sin nombre'),
            'descripcion': item.get('description') or item.get('descripcion', ''),
            'precio': item.get('price') or item.get('precio', 0),
            'categoria': item.get('category') or item.get('categoria', 'General'),
            'imagen': item.get('image') or item.get('imagen') or item.get('thumbnail', ''),
            'stock': item.get('stock', {}).get('quantity', None) if isinstance(item.get('stock'), dict)
                     else item.get('stock') or item.get('quantity'),
            'rating': item.get('rating', {}).get('rate', None) if isinstance(item.get('rating'), dict)
                      else item.get('rating'),
        })

    return productos_normalizados, None


def obtener_producto_aliado(producto_id):
    """
    Consulta el detalle de un producto aliado específico.
    """
    base_url = getattr(settings, 'EXTERNAL_API_URL', 'https://jsonplaceholder.typicode.com')
    url = f"{base_url.rstrip('/')}/products/{producto_id}"

    try:
        response = requests.get(url, timeout=TIMEOUT)
        response.raise_for_status()
        item = response.json()
    except Exception as e:
        logger.error("Error obteniendo producto aliado %s: %s", producto_id, e)
        return None, f"No se pudo obtener el producto: {e}"

    producto = {
        'id': item.get('id'),
        'nombre': item.get('title') or item.get('nombre') or item.get('name', 'Sin nombre'),
        'descripcion': item.get('description') or item.get('descripcion', ''),
        'precio': item.get('price') or item.get('precio', 0),
        'categoria': item.get('category') or item.get('categoria', 'General'),
        'imagen': item.get('image') or item.get('imagen') or item.get('thumbnail', ''),
        'stock': item.get('stock', {}).get('quantity', None) if isinstance(item.get('stock'), dict)
                 else item.get('stock') or item.get('quantity'),
        'rating': item.get('rating', {}).get('rate', None) if isinstance(item.get('rating'), dict)
                  else item.get('rating'),
    }
    return producto, None
