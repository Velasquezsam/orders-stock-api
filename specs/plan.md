# Plan técnico

Diseño aprobado el 13 de diciembre de 2026. Este plan describe el diseño; ver tasks.md para la evidencia de implementación. Consultar el [contrato funcional](spec.md) y las [tareas por etapa](tasks.md).

## 1. Arquitectura y dependencias internas

Un monolito modular permite ejecutar la API en un proceso y coordinar pedidos e inventario en PostgreSQL. La entrada HTTP llama a casos de uso. Estos dependen de entidades y puertos. Los adaptadores externos implementan los puertos. El núcleo se prueba sin servidor ni base de datos.

| Ubicación prevista | Responsabilidad |
|---|---|
| `app/main.py` | Crear FastAPI, conectar dependencias, ejecutar inicialización y montar routers |
| `app/core/` | Configuración, motor, sesiones, composición de adaptadores, arranque y traducción de errores compartidos |
| `app/modules/users/` | User, Role, registro CUSTOMER, búsqueda por correo o UUID, alta inicial idempotente y repositorio |
| `app/modules/auth/` | Rutas públicas, autenticación, puertos para hashes y tokens, adaptadores Argon2 y JWT, identidad autenticada |
| `app/modules/products/` | Product, alta administrativa, catálogo, consulta y descuento de existencias |
| `app/modules/orders/` | Order, OrderItem, OrderStatus, titularidad, consulta, cantidades, total y confirmación transaccional |

Dentro de cada módulo, crear solo lo necesario. Usar `domain/` para entidades y `domain/ports.py` para contratos de repositorios. En `application/` ubicar casos de uso y puertos de servicios externos o transacciones. Los routers, esquemas y dependencias HTTP son adaptadores de entrada. En `adapters/outbound/` ubicar criptografía o persistencia con modelos SQLModel y repositorios. El registro expuesto por auth delega en users. Orders usa el puerto de productos sin llamar a sus rutas.

## 2. Entorno previsto

| Área | Elección y finalidad |
|---|---|
| Ejecución | Python 3.12, FastAPI y `uvicorn[standard]` para HTTP |
| Entrada y configuración | `pydantic`, `pydantic-settings`, `email-validator` y `python-multipart` para el formulario OAuth2 |
| Persistencia | SQLModel, `psycopg[binary]` síncrono y PostgreSQL. Alembic versiona el esquema |
| Identidad | `PyJWT` y `pwdlib[argon2]` |
| Pruebas | `pytest` y `httpx` con TestClient |

Verificar compatibilidad y fijar versiones en `requirements.txt` durante la etapa 1. Primero proteger `.env` en Git y en el contexto de construcción. Usar solo marcadores en `.env.example`.

- PostgreSQL y conexión de la API mediante `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` y `DATABASE_URL`.
- Firma y vigencia mediante `JWT_SECRET_KEY`, `JWT_ALGORITHM` (HS256) y `ACCESS_TOKEN_EXPIRE_MINUTES`.
- Administrador inicial mediante `ADMIN_EMAIL` y `ADMIN_PASSWORD`.

Compose tendrá servicios API y PostgreSQL, volumen persistente y comprobaciones de disponibilidad de PostgreSQL y de la API (OpenAPI). Ejecutar migraciones Alembic antes del alta inicial. Probar arranque desde una base vacía y reinicio conservando el volumen. No se requiere una ruta HTTP auxiliar.

## 3. Identidad y autorización

Crear el ADMIN configurado si falta, con contraseña protegida por Argon2. Si existe como ADMIN, conservarlo. Si el correo pertenece a un CUSTOMER, detener la inicialización con un error claro sin promoverlo. Evitar exponer credenciales.

Validar el formulario OAuth2 y emitir un JWT firmado con `sub` igual al UUID del usuario y `exp` obligatorio. Validar firma con el algoritmo configurado, vencimiento e identidad. Consultar el usuario vigente en PostgreSQL para determinar su rol. Aplicar permisos y propiedad en los casos de uso. Traducir errores al contrato de la especificación en el adaptador HTTP.

## 4. Confirmación atómica y concurrencia

El caso de uso delimita una unidad de trabajo. Los repositorios de pedidos y productos reciben **la misma sesión SQLModel y participan en una única transacción PostgreSQL**. El adaptador controla la sesión. Ningún repositorio abre otra transacción ni ejecuta un commit independiente.

1. Con el CUSTOMER identificado, iniciar la transacción y leer el pedido con `SELECT ... FOR UPDATE`. Verificar propiedad, estado PENDING y presencia de elementos después de adquirir el bloqueo.
2. Leer y bloquear las filas de todos los productos en orden estable de UUID. Usar ese orden en todas las confirmaciones para reducir el riesgo de interbloqueos. Verificar cantidades contra el stock vigente bajo bloqueo.
3. Validar todos los productos antes de descontar. Aplicar los descuentos, verificar el total y marcar el pedido CONFIRMED dentro de la misma transacción.
4. Ejecutar un solo `commit()` al terminar. Un `flush()` no confirma la operación. Ante cualquier fallo antes de completar la transacción, ejecutar `rollback()` de pedidos e inventario. Responder con éxito solo tras confirmar.
5. Al agregar productos, bloquear primero la misma fila del pedido y volver a comprobar estado y propiedad antes de escribir elementos y total. Así se serializan la edición y la confirmación.

Probar con dos sesiones independientes y operaciones sincronizadas sobre PostgreSQL real. Verificar desde una sesión nueva el estado final del pedido, elementos y stock para todos los escenarios de [aceptación](spec.md#7-escenarios-críticos-de-aceptación). Incluir un fallo inducido tras una escritura para comprobar la reversión.

## 5. Secuencia de entrega

Cerrar documentación, preparar entorno e infraestructura, desarrollar identidad, catálogo y pedidos, y completar confirmación y pruebas integrales. Aplicar RED, GREEN y refactorización por comportamiento desde la primera funcionalidad. Las etapas 7 y 8 consolidan regresión, demostración y entrega. El [listado de tareas](tasks.md) especifica las dependencias, pruebas y resultados requeridos.

## 6. Mejora de catálogo (FR-14 / AC-14)

La entidad elimina espacios exteriores y limita el nombre a 200 caracteres. La revisión 0005 agrega una columna generada `name_key = lower(btrim(name))` y una restricción UNIQUE en PostgreSQL. El repositorio usa INSERT ON CONFLICT DO NOTHING sobre dicha restricción y devuelve un booleano; el caso de uso interpreta el conflicto y el router responde 409. La restricción evita condiciones de carrera sin acoplar el núcleo a SQL. No se cambia el UUID ni el stock del producto existente. Si hay duplicados previos, la migración falla de forma transaccional: no se borran ni fusionan datos. Para comprobar la versión usar una base nueva; la reconciliación de datos antiguos requiere decisión explícita del equipo.
