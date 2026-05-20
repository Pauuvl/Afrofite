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
