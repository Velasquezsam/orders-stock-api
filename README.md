# Orders Stock API

Backend REST para gestionar productos, existencias y pedidos. Proyecto final de Desarrollo de APIs con Python, Escuela de Ingeniería Informática, Universidad Católica Andrés Bello (UCAB).

## Integrantes

- Daniela Silva
- Samuel Velásquez

## Requisitos

- Git.
- Docker con Docker Compose v2 (Docker Desktop en Windows).
- Python 3.12 solo si se desea generar secretos o ejecutar pruebas de dominio fuera de Docker. La API y PostgreSQL se ejecutan en contenedores.

## Configuración y ejecución

Desde la raíz del repositorio, en PowerShell:

```powershell
Copy-Item .env.example .env
```

Ejecutar la copia únicamente si `.env` aún no existe. Editar `.env` y asignar valores distintos y privados a `POSTGRES_PASSWORD`, `JWT_SECRET_KEY`, `ADMIN_PASSWORD` y `TEST_DB_PASSWORD`. Para generar cada valor, si Python está instalado:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

No publicar estos valores ni subir `.env` a Git. Si ya existe un volumen PostgreSQL, conservar las credenciales con que se inicializó. Usar valores hexadecimales para las contraseñas de PostgreSQL o codificar los caracteres especiales en la URL de conexión.

| Variable | Uso |
|---|---|
| `POSTGRES_DB` | Base de datos de desarrollo (por defecto en la plantilla, `orders_stock`) |
| `POSTGRES_USER` | Usuario de PostgreSQL de desarrollo |
| `POSTGRES_PASSWORD` | Contraseña de PostgreSQL |
| `DATABASE_URL` | Conexión de la API; Compose la construye con el host `db` si se deja vacía |
| `JWT_SECRET_KEY` | Secreto de firma, mínimo 32 caracteres |
| `JWT_ALGORITHM` | Algoritmo HS256 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Vigencia del token en minutos (30 por defecto) |
| `ADMIN_EMAIL` | Correo del administrador inicial |
| `ADMIN_PASSWORD` | Contraseña inicial del administrador |
| `TEST_DB_PASSWORD` | Contraseña exclusiva de PostgreSQL de pruebas |

```powershell
docker compose up -d --build --wait
docker compose ps
docker compose exec -T api alembic current
docker compose exec -T api alembic check
```

Abrir [Swagger UI](http://127.0.0.1:8000/docs). El esquema OpenAPI está en `http://127.0.0.1:8000/openapi.json`. Si la API no arranca, revisar `docker compose logs api` sin publicar información sensible.

El servicio `api` ejecuta `alembic upgrade head` antes de Uvicorn. Al iniciar FastAPI, se crea el ADMIN con las variables de entorno si no existe. Su contraseña se almacena como hash Argon2; los reinicios no duplican el usuario ni cambian su hash. Si el correo configurado pertenece a un CUSTOMER, el arranque falla sin promoverlo. Cambiar `ADMIN_PASSWORD` después de crear el administrador no modifica su contraseña existente.

Para detener y reanudar conservando datos:

```powershell
docker compose stop
docker compose up -d --wait
```

El volumen `postgres_data` mantiene los datos. No usar `docker compose down -v` sobre el entorno de desarrollo si se desea conservarlos.

## Pruebas

Para verificar esta revisión completa en un entorno independiente, seguir [VERIFICACION.md](VERIFICACION.md). La migración esperada es `0005 (head)`. Si una base anterior contiene nombres repetidos, la migración se detendrá sin borrar datos; no eliminar el volumen ni fusionar filas automáticamente.

```powershell
docker compose -p orders-stock-test -f compose.test.yml run --build --rm tests
```

La suite usa Pytest y una base PostgreSQL aislada (`db-test`, `orders_stock_test`) con almacenamiento temporal; no modifica los datos de desarrollo. Las pruebas unitarias verifican entidades y reglas; las de aplicación verifican casos de uso con dobles; las de integración comprueban HTTP, autenticación, roles, migraciones, persistencia y transacciones, incluidos los escenarios concurrentes de confirmación.

Para limitar las pruebas al núcleo:

```powershell
docker compose -p orders-stock-test -f compose.test.yml run --build --rm tests python -m pytest --assert=plain -p no:cacheprovider -q tests/unit tests/application
```

Para detener únicamente el entorno de pruebas:

```powershell
docker compose -p orders-stock-test -f compose.test.yml down
```

Resultado de la validación final del 16 de diciembre de 2026: **114 pruebas aprobadas, 1 advertencia de deprecación, 0 fallos**; prueba HTTP y persistencia tras recrear contenedores aprobadas. La evidencia observada y las comprobaciones pendientes de entrega se mantienen en [tasks.md](specs/tasks.md) y [memory.md](memory.md).

## Arquitectura

Monolito modular con arquitectura hexagonal. FastAPI y PostgreSQL son adaptadores externos al núcleo de negocio.

```text
HTTP / Swagger
      |
      v
Routers y dependencias (adaptador de entrada FastAPI)
      |
      v
Casos de uso (application) ---> Entidades y puertos (domain)
      |
      v
Adaptadores de salida (SQLModel, Argon2, JWT)
      |
      v
PostgreSQL (persistencia)
```

| Ruta | Responsabilidad |
|---|---|
| `app/main.py` | Composición de FastAPI, routers y arranque del ADMIN |
| `app/core/` | Configuración, motor y sesiones de base de datos |
| `app/modules/users/` | Usuarios, roles, registro y administrador inicial |
| `app/modules/auth/` | OAuth2, JWT, hashing, autenticación y autorización |
| `app/modules/products/` | Catálogo, precios y existencias |
| `app/modules/orders/` | Pedidos, elementos, propiedad, total y confirmación |
| `alembic/` | Migraciones del esquema PostgreSQL |
| `tests/` | Pruebas de dominio, aplicación e integración |
| `specs/`, `docs/` | Especificación, plan, tareas y registro de prompts |

El dominio usa clases Python sin FastAPI ni SQLModel. Los casos de uso coordinan entidades y puertos (contratos `Protocol` de repositorios). Los adaptadores implementan persistencia y traducen solicitudes HTTP; la sesión compartida se inyecta en los repositorios. La confirmación utiliza el esquema 0004; la revisión 0005 incorpora la unicidad de nombres de productos.

### Decisiones de diseño

- Catálogo sin nombres duplicados (mejora adicional): ignora diferencias de mayúsculas/minúsculas y espacios exteriores. Los nombres tienen máximo 200 caracteres; variantes distintas deben tener nombres distintos. La restricción UNIQUE de PostgreSQL impide altas simultáneas duplicadas.
- UUID v4 como claves primarias y foráneas en usuarios, productos, pedidos y elementos.
- Precios y totales con `Decimal`, columnas `NUMERIC` y fecha de creación UTC.
- Se conserva el precio unitario al agregar el producto; repetirlo acumula cantidades. El total es la suma de cantidad por precio unitario.
- Un pedido nace PENDING. Agregar artículos no reserva ni descuenta stock. Solo el propietario CUSTOMER puede modificarlo y confirmarlo; ADMIN puede consultar todos los pedidos.
- Confirmación atómica: se bloquea el pedido y después los productos por UUID con `SELECT FOR UPDATE`, se comprueba todo el stock, se aplican los descuentos y se cambia el estado a CONFIRMED. Ambos repositorios usan la misma sesión; el adaptador HTTP hace un único `commit` o `rollback`. Esto evita doble descuento y cambios parciales.
- OAuth2 con formulario de contraseña, JWT HS256 con identidad y expiración, Argon2 para contraseñas. El perfil vigente se consulta en la base de datos y no se confía en roles enviados por el cliente.
- No se implementan frontend, pagos ni edición manual de stock porque no forman parte del alcance obligatorio.

## Autenticación y endpoints

En Swagger, usar `Authorize`, escribir el correo en `username` y la contraseña en `password`; no se necesita `client_id` ni `client_secret`. También se puede llamar `POST /auth/token` con formulario `application/x-www-form-urlencoded` (campos `username`, `password`) y enviar el token devuelto en `Authorization: Bearer <token>` en las rutas protegidas. No compartir tokens.

| Método y ruta | Rol | Resultado |
|---|---|---|
| `POST /auth/register` | Público | 201, registra CUSTOMER |
| `POST /auth/token` | Público | 200, token JWT |
| `POST /products` | ADMIN | 201, crea producto; 409 si nombre duplicado |
| `GET /products` | ADMIN/CUSTOMER | 200, catálogo con stock |
| `GET /products/{id}` | ADMIN/CUSTOMER | 200, detalle con stock |
| `POST /orders` | CUSTOMER | 201, pedido PENDING |
| `GET /orders` | ADMIN/CUSTOMER | 200, todos o propios según el rol |
| `GET /orders/{id}` | ADMIN/CUSTOMER | 200, detalle autorizado |
| `POST /orders/{id}/items` | CUSTOMER propietario | 200, agrega o acumula |
| `POST /orders/{id}/confirm` | CUSTOMER propietario | 200, confirma y descuenta |

Errores: 401 (identidad ausente/inválida), 403 (sin permiso), 404 (recurso inexistente), 409 (conflicto, por ejemplo falta de stock o pedido cerrado), 422 (entrada inválida).

## Demostración funcional en Swagger

1. Autorizar como ADMIN inicial y crear un producto con `POST /products`: `{"name":"Teclado","description":"Producto de demostración","price":"10.25","stock":5}`. Guardar su UUID. Repetir con el mismo nombre: 409. Si ya existe el nombre de demostración, elegir uno nuevo.
2. Cerrar la autorización y registrar un CUSTOMER con `POST /auth/register`, enviando un correo nuevo y una contraseña de prueba elegida localmente. No enviar `role`. Autorizar como ese CUSTOMER.
3. Consultar `GET /products`. Intentar crear un producto: debe devolver 403.
4. Crear un pedido con `POST /orders` (sin cuerpo o `{}`). Guardar su UUID. Intentar confirmar vacío: 409.
5. Agregar al pedido mediante `POST /orders/{id}/items` con `{"product_id":"UUID_DEL_PRODUCTO","quantity":2}` (sustituir por UUID real). El total debe ser 20.50 y el stock debe seguir en 5.
6. Confirmar con `POST /orders/{id}/confirm`, sin cuerpo. Debe devolver CONFIRMED, total 20.50 y stock 3 al consultar el producto. Repetir la confirmación: 409 y stock sin cambios.
7. Crear otro pedido, solicitar 4 unidades y confirmar: 409; el pedido debe seguir PENDING y el stock en 3.
8. Registrar un segundo cliente y comprobar que no puede consultar, modificar ni confirmar pedidos del primero. Autorizar como ADMIN: debe poder consultar todos y no confirmar pedidos.
9. Detener y reanudar Compose sin eliminar el volumen. Comprobar que los pedidos, usuarios y stock continúan disponibles.
10. Ejecutar las pruebas automatizadas del apartado anterior y comprobar su resultado.

## Proceso de desarrollo

- [Especificación](specs/spec.md): requisitos FR, criterios AC y reglas RN.
- [Plan](specs/plan.md): arquitectura y decisiones técnicas.
- [Tareas y evidencias](specs/tasks.md): secuencia, trazabilidad y verificaciones TDD.
- [Registro de prompts](docs/PROMPTS.md): instrucciones relevantes dirigidas al agente.
- [Memoria](memory.md): estado y pendientes.
- [AGENTS.md](AGENTS.md): convenciones de trabajo.
