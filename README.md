# Arquitectura — Afrodite Beauty E-commerce

## Visión general

Afrodite es una aplicación web de e-commerce de cosméticos (skincare y maquillaje) construida con **Django 6** siguiendo una arquitectura en **3 capas** con inversión de dependencias (DIP). La separación entre vistas, servicios y repositorios permite cambiar la implementación de persistencia sin afectar la lógica de negocio, y facilita la escritura de pruebas unitarias aisladas.

---

## Stack tecnológico

| Componente | Tecnología |
|---|---|
| Backend framework | Django 6.0.3 |
| Lenguaje | Python 3.12 |
| Base de datos (producción) | PostgreSQL 16 |
| Base de datos (tests) | SQLite en memoria |
| Servidor WSGI | Gunicorn (3 workers) |
| Archivos estáticos | WhiteNoise |
| Imágenes de productos | Pillow + Django `ImageField` |
| Generación de PDFs | ReportLab |
| Contenerización | Docker + Docker Compose |
| Internacionalización | Django i18n (ES / EN) |

---

## Estructura de apps

```
Afrodite/
├── Afrodite/          # Proyecto Django: settings, urls raíz, wsgi
├── catalogo/          # Productos, catálogo, sistema de recomendaciones
├── carrito/           # Carrito, órdenes, pagos
├── usuarios/          # Autenticación, perfil, direcciones
├── contacto/          # Formulario de contacto / mensajes
├── panel_admin/       # Panel interno (is_staff) para gestión
├── templates/         # Templates globales (index, base, catalogo)
├── static/            # CSS, JS, imágenes estáticas
├── media/             # Uploads: imágenes de productos, cheques PDF
├── locale/            # Traducciones ES/EN
└── docker/            # entrypoint.sh
```

---

## Capas de la arquitectura

### Capa 1 — Vistas

Las vistas son funciones Django puras. Su única responsabilidad es recibir el `request`, delegar al servicio correspondiente y retornar un `render` o `redirect`. No contienen lógica de negocio ni acceden directamente al ORM.

| App | Vistas principales |
|---|---|
| `catalogo` | `index`, `catalogo`, `api_productos` |
| `carrito` | `cart_detail`, `agregar_producto`, `checkout`, `pago_exitoso` |
| `usuarios` | `vista_registro`, `vista_login`, `vista_perfil`, `agregar/editar/eliminar_direccion` |
| `panel_admin` | `dashboard`, `pedidos`, `catalogo_lista`, `mensajes` |

### Capa 2 — Servicios

Contienen toda la lógica de negocio. Reciben dependencias por constructor (DIP), lo que permite inyectar repositorios mock en los tests.

**`CatalogoService`**
- `obtener_skincare()` — productos filtrados por categoría
- `obtener_maquillaje()` — ídem
- `obtener_recomendados(tipo_piel, limite)` — filtra por `tipo_piel` del perfil del usuario
- `obtener_productos_disponibles()` — solo productos con `stock > 0`

**`CartService`**
- `agregar_producto(user, product_id, quantity)` — valida stock antes de agregar
- `calcular_total(cart)` — suma `precio × quantity` de todos los ítems
- `procesar_checkout(user, metodo_pago)` — operación atómica: crea `Order`, crea `OrderItem`s, descuenta stock, procesa pago, desactiva carrito

**`AdminService`**
- `dashboard_data()` — métricas agregadas para el panel
- `listar_pedidos(estado)` — filtro opcional por estado
- `listar_mensajes(solo_nuevos)` — mensajes de contacto con filtro de leídos

**`obtener_tipo_piel_usuario(request)`** — helper que extrae `PerfilUsuario.tipo_piel` del usuario autenticado; retorna `None` si es anónimo.

### Capa 3 — Repositorios y Modelos

Los repositorios encapsulan todas las consultas al ORM. Los servicios dependen de interfaces abstractas (`ProductRepository`, `ProcesadorPago`), no de las implementaciones concretas.

**`DjangoProductRepository`** implementa `ProductRepository`:
- `get_by_categoria(categoria)`
- `get_recomendados(tipo_piel, limite)` — filtra `tipo_piel__in=[tipo_piel, 'todos']`
- `get_disponibles()` — `stock__gt=0`

**`CartRepository`** gestiona todo el ciclo de compra:
- `get_or_create_cart(user)`, `get_cart_items(cart)`, `create_cart_item(...)`, `delete_item(...)`
- `create_order(user, total)`, `create_order_item(...)`, `update_stock(...)`
- `create_payment(order, metodo, resultado)`

**`DjangoAdminRepository`** implementa `AdminRepository`.

---

## Modelos de datos

### `catalogo` — `Producto`
```
nombre          CharField(200)
descripcion     TextField
precio          DecimalField(10,2)
categoria       CharField  choices: skincare | maquillaje
imagen          ImageField
tipo_piel       CharField  choices: todos | normal | seca | grasa | mixta | sensible
stock           PositiveIntegerField
agotado         @property → stock == 0
```

### `carrito` — Ciclo de compra
```
Cart            user(FK) · is_active · created_at · updated_at
CartItem        cart(FK) · product(FK→Producto) · quantity
Order           user(FK) · total · status(pending|paid|cancelled) · created_at
OrderItem       order(FK) · product(FK) · product_name(snapshot) · unit_price(snapshot) · quantity
Payment         order(FK) · method(card|transfer|check) · status · transaction_id · payment_file
```

> `OrderItem` guarda `product_name` y `unit_price` como snapshot al momento de la compra, de modo que si el producto se modifica o elimina el historial de órdenes permanece íntegro.

### `usuarios` — Perfil extendido
```
PerfilUsuario       usuario(OneToOne→User) · tipo_piel · telefono · documento_identidad
DireccionUsuario    perfil(FK) · direccion · ciudad · departamento · pais · es_predeterminada
```

### `contacto` — `MensajeContacto`
```
nombre · email · asunto(choices) · mensaje · leido · creado_en
```

---

## Sistema de recomendaciones por tipo de piel

El flujo completo desde la solicitud HTTP hasta la respuesta:

```
HTTP Request
    ↓
catalogo/views.py → obtener_tipo_piel_usuario(request)
                         ↓
                    PerfilUsuario.tipo_piel  (None si anónimo)
                         ↓
    CatalogoService.obtener_recomendados(tipo_piel, limite=4)
                         ↓
    DjangoProductRepository.get_recomendados(tipo_piel)
                         ↓
    Producto.objects.filter(tipo_piel__in=[tipo_piel, 'todos'])
                         ↓
    render(request, template, {'recomendados': queryset})
```

Si el usuario no está autenticado o no tiene tipo de piel definido, `obtener_recomendados` recibe `None` y retorna lista vacía (la vista no muestra la sección de recomendaciones).

---

## Flujo de compra completo

```
1. Catálogo      → usuario agrega producto → POST /carrito/agregar/
                   CartService.agregar_producto() valida stock
2. Carrito       → usuario revisa ítems   → GET  /carrito/
3. Checkout      → usuario elige método   → GET  /carrito/checkout/
4. Procesar      → POST /carrito/checkout/
                   CartService.procesar_checkout() [atomic]:
                     a. Crear Order (status=paid)
                     b. Crear OrderItem por cada CartItem (con snapshot de precio)
                     c. Descontar stock de cada Producto
                     d. Llamar procesador de pago según método:
                          card     → PagoTarjeta     → status: completed
                          transfer → PagoTransferencia → status: pending
                          check    → PagoChequePDF   → genera PDF con ReportLab
                     e. Crear Payment con resultado del procesador
                     f. cart.is_active = False
5. Confirmación  → redirect /carrito/pago_exitoso/<order_id>/
```

### Procesadores de pago (patrón Strategy)

```python
# Interfaz
class ProcesadorPago(ABC):
    def procesar(self, order) -> dict: ...

# Implementaciones
PagoTarjeta       → transaction_id: 'TARJETA-{id}',     status: completed
PagoTransferencia → transaction_id: 'TRANSFERENCIA-{id}', status: pending
PagoChequePDF     → genera PDF en media/cheques/, status: pending
```

---

## Panel de administración interno

Accesible en `/mi-panel/`, protegido por el decorador `@admin_required` (requiere `user.is_staff`). Funcionalidades:

- **Dashboard** — métricas globales (total pedidos, ingresos, mensajes sin leer)
- **Pedidos** — listado filtrable por estado, cambio de estado desde detalle
- **Catálogo** — CRUD completo de productos con carga de imagen
- **Mensajes** — bandeja de contacto con marcado de leído automático al abrir

El conteo de mensajes sin leer se inyecta globalmente en todos los templates del panel mediante el context processor `panel_admin.context_processors.mensajes_sin_leer`.

---

## Internacionalización

La app soporta **español (ES)** e **inglés (EN)** mediante el sistema i18n de Django:

- `USE_I18N = True`, `LANGUAGE_CODE = 'es'`
- Cookie de idioma con duración de 1 año (`LANGUAGE_COOKIE_AGE`)
- Ruta `/i18n/` para cambio de idioma desde el frontend
- Traducciones en `locale/` (archivos `.po` / `.mo`)

---

## Infraestructura Docker

```yaml
# Servicios
afrodite_db   → PostgreSQL 16 (puerto 5432, volumen pgdata)
afrodite_web  → Django + Gunicorn (puerto 80 → 8000)
adminer       → Interfaz web para la DB (puerto 8080)
```

El `entrypoint.sh` espera a que PostgreSQL esté disponible (via `nc`) antes de ejecutar `migrate` y levantar Gunicorn.

Para tests, `settings.py` detecta `"test"` en `sys.argv` y usa SQLite en memoria, sin necesidad de PostgreSQL.

---

## Testing

```bash
python manage.py test          # todos los tests
python manage.py test catalogo # solo app catalogo
python manage.py test carrito  # solo app carrito
```

Los tests cubren:
- Modelo `Producto`: creación, propiedad `agotado`, `__str__`
- Filtrado por tipo de piel a nivel ORM y a nivel servicio
- `CartService`: agregar producto, agregar producto agotado (falla esperada)
- `procesar_checkout`: crea `Order` + `Payment`, desactiva carrito, descuenta stock

---

## Autores por módulo

| Módulo | Autores |
|---|---|
| `catalogo` models/views | Paulina Velásquez Londoño, Helen Sanabria |
| `carrito` models/views | Viviana Arango Tabares, Helen Sanabria |
| `usuarios` | Helen Sanabria |
| `contacto` | Paulina Velásquez Londoño, Helen Sanabria |
| Refactor DIP / repositorios | David Ballesteros Jaimes |
| Tests carrito | Viviana Arango Tabares |
| Tests catalogo | Helen Sanabria |


# Onboarding — Afrodite Beauty E-commerce

Bienvenida al proyecto **Afrodite**, una tienda de cosméticos (skincare y maquillaje) desarrollada con Django 6 y PostgreSQL. Esta guía te lleva desde cero hasta tener el proyecto corriendo localmente en menos de 10 minutos.

---

## Requisitos previos

| Herramienta | Versión mínima | Verificar con |
|---|---|---|
| Python | 3.12 | `python --version` |
| Docker | 24+ | `docker --version` |
| Docker Compose | 2.x (plugin) | `docker compose version` |
| Git | cualquiera | `git --version` |

> Si prefieres correr el proyecto **sin Docker**, necesitas PostgreSQL 16 instalado localmente.

---

## 1. Clonar el repositorio

```bash
git clone <url-del-repositorio>
cd Afrodite
```

---

## 2. Levantar con Docker (recomendado)

```bash
docker compose up --build
```

Esto levanta 3 servicios:

| Servicio | URL | Descripción |
|---|---|---|
| Aplicación web | http://localhost | Django + Gunicorn |
| Adminer (DB UI) | http://localhost:8080 | Interfaz visual para PostgreSQL |
| PostgreSQL | localhost:5432 | Base de datos |

El `entrypoint.sh` se encarga automáticamente de:
1. Esperar a que PostgreSQL esté listo
2. Ejecutar `python manage.py migrate`
3. Iniciar Gunicorn con 3 workers

Para detener:
```bash
docker compose down          # detiene contenedores
docker compose down -v       # detiene y borra volúmenes (incluye la DB)
```

---

## 3. Levantar sin Docker (entorno virtual)

```bash
# Crear y activar entorno virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno (o editar settings.py temporalmente)
export POSTGRES_DB=afrodite
export POSTGRES_USER=afrodite_usr
export POSTGRES_PASSWORD=afrodite_pwd
export POSTGRES_HOST=localhost
export POSTGRES_PORT=5432

# Aplicar migraciones
python manage.py migrate

# Correr el servidor de desarrollo
python manage.py runserver
```

La app queda disponible en http://localhost:8000.

> Para usar SQLite en lugar de PostgreSQL en desarrollo, descomenta el bloque `sqlite3` en `Afrodite/settings.py` y comenta el bloque `postgresql`.

---

## 4. Crear superusuario

Para acceder al panel de administración interno (`/mi-panel/`) necesitas un usuario con `is_staff=True`:

```bash
# Con Docker
docker compose exec afrodite python manage.py createsuperuser

# Sin Docker
python manage.py createsuperuser
```

Completa: username, email, password. Luego entra a http://localhost/mi-panel/.

---

## 5. Cargar datos de prueba

Si el proyecto incluye un `backup.sql`:

```bash
# Restaurar en el contenedor de PostgreSQL
docker compose exec -T afrodite_db psql -U afrodite_psql_usr afrodite < backup.sql
```

O cargar productos manualmente desde el panel en http://localhost/mi-panel/catalogo/nuevo/.

---

## 6. Ejecutar tests

```bash
# Con Docker
docker compose exec afrodite python manage.py test

# Sin Docker
python manage.py test

# Por app individual
python manage.py test catalogo
python manage.py test carrito
```

Los tests usan SQLite en memoria automáticamente (sin necesidad de PostgreSQL).

---

## 7. Estructura de carpetas clave

```
Afrodite/
├── Afrodite/
│   ├── settings.py          ← Configuración principal (DB, apps, i18n, media)
│   ├── urls.py              ← Rutas raíz del proyecto
│   └── wsgi.py
│
├── catalogo/
│   ├── models.py            ← Modelo Producto (tipo_piel, stock, categoria)
│   ├── views.py             ← index, catalogo, api_productos
│   ├── services.py          ← CatalogoService, obtener_tipo_piel_usuario
│   └── repositories/
│       ├── product_repository.py         ← Interfaz abstracta
│       └── django_product_repository.py  ← Implementación con ORM
│
├── carrito/
│   ├── models.py            ← Cart, CartItem, Order, OrderItem, Payment
│   ├── views.py             ← cart_detail, agregar, checkout, pago_exitoso
│   ├── services.py          ← CartService (lógica de compra)
│   └── repositories/
│       ├── cart_repository.py       ← Acceso a DB del carrito
│       ├── payment_repository.py    ← Interfaz ProcesadorPago
│       └── payment_processors.py    ← PagoTarjeta, Transferencia, ChequePDF
│
├── usuarios/
│   ├── models.py            ← PerfilUsuario, DireccionUsuario
│   ├── views.py             ← registro, login, logout, perfil, direcciones
│   └── forms.py             ← FormularioRegistro, Login, Perfil, Dirección
│
├── contacto/
│   ├── models.py            ← MensajeContacto
│   └── views.py             ← formulario de contacto
│
├── panel_admin/
│   ├── views.py             ← dashboard, pedidos, catalogo CRUD, mensajes
│   ├── services.py          ← AdminService
│   └── context_processors.py ← mensajes_sin_leer (inyectado globalmente)
│
├── templates/               ← Templates globales (index.html, base.html)
├── static/                  ← CSS, JS, fuentes
├── media/                   ← Uploads en runtime (imágenes, cheques PDF)
├── locale/                  ← Traducciones ES/EN
├── docker/
│   └── entrypoint.sh        ← Espera DB → migrate → gunicorn
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

---

## 8. Rutas de la aplicación

| Ruta | Descripción | Acceso |
|---|---|---|
| `/` | Página principal con destacados y recomendados | Público |
| `/catalogo/` | Catálogo completo con filtros | Público |
| `/carrito/` | Detalle del carrito activo | Login requerido |
| `/carrito/agregar/` | Agregar producto al carrito (POST) | Login requerido |
| `/carrito/checkout/` | Pantalla de pago | Login requerido |
| `/carrito/pago_exitoso/<id>/` | Confirmación de orden | Login requerido |
| `/registro/` | Crear cuenta | Público |
| `/login/` | Iniciar sesión | Público |
| `/perfil/` | Ver y editar perfil + tipo de piel | Login requerido |
| `/contacto/` | Formulario de contacto | Público |
| `/mi-panel/` | Panel admin interno | `is_staff` requerido |
| `/mi-panel/pedidos/` | Gestión de órdenes | `is_staff` requerido |
| `/mi-panel/catalogo/` | CRUD de productos | `is_staff` requerido |
| `/mi-panel/mensajes/` | Bandeja de contacto | `is_staff` requerido |

---

## 9. Variables de entorno

Todas se configuran en `docker-compose.yml` o como variables del sistema:

| Variable | Default | Descripción |
|---|---|---|
| `POSTGRES_DB` | `afrodite` | Nombre de la base de datos |
| `POSTGRES_USER` | `afrodite_usr` | Usuario de PostgreSQL |
| `POSTGRES_PASSWORD` | `afrodite_pwd` | Contraseña |
| `POSTGRES_HOST` | `localhost` | Host de la DB |
| `POSTGRES_PORT` | `5432` | Puerto |

> En producción, reemplaza `SECRET_KEY` en `settings.py` por una clave segura y cambia `DEBUG = False`.

---

## 10. Funcionalidades del sistema

### Catálogo y recomendaciones
- Productos divididos en **Skincare** y **Maquillaje**
- Cada producto tiene un `tipo_piel` asociado (`normal`, `seca`, `grasa`, `mixta`, `sensible`, `todos`)
- Al iniciar sesión, la página principal y el catálogo muestran una sección de **productos recomendados** basada en el tipo de piel guardado en el perfil del usuario
- Si el usuario no tiene tipo de piel definido, la sección no aparece

### Gestión de usuarios
- Registro con nombre, apellido, email y contraseña
- Al registrarse se crea automáticamente un `PerfilUsuario` vinculado
- Desde `/perfil/` el usuario puede actualizar su tipo de piel, teléfono y gestionar múltiples direcciones de envío (con opción de predeterminada)

### Carrito y compra
- Carrito persistente por usuario (modelo `Cart` en DB, no en sesión)
- Validación de stock antes de agregar: no permite agregar más unidades de las disponibles ni productos agotados
- El checkout soporta 3 métodos de pago:
  - **Tarjeta** → pago inmediato, `status: completed`
  - **Transferencia** → queda pendiente, `status: pending`
  - **Cheque PDF** → genera un PDF descargable con datos de la orden, `status: pending`
- Al completar la compra, el stock se descuenta y el carrito se desactiva

### Panel de administración interno
- Accesible solo para usuarios con `is_staff = True`
- **Dashboard** con métricas en tiempo real
- **Pedidos**: listado con filtro por estado, cambio de estado desde el detalle
- **Catálogo**: crear, editar y eliminar productos con imagen
- **Mensajes**: bandeja de contacto, marcado automático como leído al abrir

---

## 11. Idioma

La aplicación está internacionalizada en **español** (por defecto) e **inglés**. El usuario puede cambiar el idioma desde el frontend; la preferencia se guarda en una cookie durante 1 año.

Para regenerar los archivos de traducción:
```bash
python manage.py makemessages -l en
python manage.py compilemessages
```

---

## Contacto del equipo

| Módulo | Responsable |
|---|---|
| Catálogo, recomendaciones, contacto | Paulina Velásquez Londoño |
| Autenticación, usuarios, carrito | Helen Sanabria |
| Lógica de carrito, pagos, tests | Viviana Arango Tabares |
| Refactor DIP, repositorios, panel admin | David Ballesteros Jaimes |
