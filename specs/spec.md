# Especificación técnica — API de Gestión de Pedidos y Stock

Estado: propuesta inicial para revisión del equipo. Fuente: enunciado `proyecto_final (1) (1).md`, secciones 1–27. No se ha implementado ni verificado código. Los identificadores FR y AC de este documento son propios; RN-01 a RN-08 conservan los del enunciado.

## 1. Propósito y alcance

Backend REST para administrar catálogo, inventario y pedidos de clientes. FastAPI, PostgreSQL, OAuth2 con JWT, arquitectura hexagonal, SDD, TDD, Docker Compose y Git/GitHub son requisitos. No se incluye frontend, pagos, facturación, envíos, recuperación de contraseña ni administración completa de usuarios. Entrega: URL GitHub hasta el 16 de diciembre de 2026 a las 11:59 p. m.; equipo de 2 o 3; defensa individual obligatoria.

## 2. Decisiones técnicas propuestas

- Python, FastAPI, Pydantic, SQLModel, Alembic, PostgreSQL, Pytest, HTTPX, driver PostgreSQL síncrono (por ejemplo psycopg), PyJWT y pwdlib con Argon2. Confirmar versiones compatibles al inicializar.
- Monolito modular: `users`, `auth`, `products`, `orders`. Sin microservicios.
- UUID generados por la aplicación con `uuid4`; fechas UTC; dinero `Decimal` y `NUMERIC` con escala definida (propuesta: dos decimales).
- Usar correo electrónico como identificador de inicio de sesión, único y normalizado. Registro público sin campo de rol; rechazar campos extra para impedir intentos explícitos de asignación.
- Estados propuestos: PENDING y CONFIRMED. Solo pedidos PENDING admiten productos o confirmación. El pedido vacío recién creado tiene total cero.
- No reservar stock al añadir elementos; verificar y descontar al confirmar. Precio unitario capturado al añadir producto, persistido en el elemento; repetir producto incrementa la cantidad conservando ese precio. Son decisiones no fijadas en el enunciado.
- Precio positivo; stock inicial entero no negativo; cantidades enteras positivas. No exponer edición de stock ni otros CRUD no requeridos.
- Acceso síncrono, como referencia del curso. SQLModel y FastAPI quedan fuera del núcleo. Los puertos permiten pruebas con fakes.
- ADMIN puede consultar pedidos de todos los clientes; no crear ni confirmar pedidos. CUSTOMER únicamente sus propios pedidos. Para acceso ajeno se propone 403; documentar y aplicar consistentemente.
- Las rutas, nombres, estados y códigos propuestos se ajustarán si el equipo acuerda otra decisión compatible con el enunciado.

## 3. Modelo de datos

| Entidad | Campos propuestos | Restricciones |
|---|---|---|
| User | id UUID, email, password_hash, role | email UNIQUE; ADMIN/CUSTOMER |
| Product | id UUID, name, description opcional, price, stock | price > 0, stock >= 0 |
| Order | id UUID, customer_id UUID, created_at, status, total | FK users; PENDING/CONFIRMED; total >= 0 |
| OrderItem | id UUID, order_id UUID, product_id UUID, quantity, unit_price | FK orders/products; quantity > 0; UNIQUE(order_id, product_id) |

Relaciones: User 1:N Order; Order 1:N OrderItem; Product 1:N OrderItem. OrderItem materializa la relación N:M entre pedidos y productos. No se guardan contraseñas en claro ni tokens de acceso en tablas. Los constraints de PostgreSQL complementan, no sustituyen, las reglas del dominio.

## 4. Contrato HTTP propuesto

| Método y ruta | Permiso | Éxito | Errores esperados |
|---|---|---|---|
| POST /auth/register | Público | 201 | 409 email duplicado, 422 datos inválidos |
| POST /auth/token | Público | 200 | 401 credenciales inválidas, 422 formulario inválido |
| GET /health | Público (auxiliar propuesto) | 200 | — |
| POST /products | ADMIN | 201 | 401, 403, 422 |
| GET /products | ADMIN/CUSTOMER | 200 | 401 |
| GET /products/{id} | ADMIN/CUSTOMER | 200 | 401, 404, 422 |
| POST /orders | CUSTOMER | 201 | 401, 403 |
| GET /orders | ADMIN: todos; CUSTOMER: propios | 200 | 401 |
| GET /orders/{id} | ADMIN: todos; CUSTOMER: propios | 200 | 401, 403, 404, 422 |
| POST /orders/{id}/items | CUSTOMER propietario | 200 | 401, 403, 404, 409, 422 |
| POST /orders/{id}/confirm | CUSTOMER propietario | 200 | 401, 403, 404, 409, 422 |

Disponibilidad de stock incluida en GET /products y GET /products/{id}. 401: autenticación ausente o inválida; 403: identidad válida sin permiso; 404: recurso inexistente; 409: conflicto de estado o duplicado; 422: validación de entrada. No exponer password_hash en las respuestas. No aceptar customer_id, total, role ni status del cliente cuando los determina el servidor.

## 5. Requisitos, criterios y pruebas

| FR | Criterio de aceptación (AC) | Prueba planificada |
|---|---|---|
| FR-01 Registro | AC-01: registro válido crea CUSTOMER y devuelve 201; contraseña hasheada; email duplicado 409; intento de rol ADMIN rechazado | test_register_customer, test_register_duplicate, test_register_rejects_role |
| FR-02 ADMIN inicial | AC-02: con variables válidas y sin usuario inicial se crea ADMIN; al reiniciar no se duplica ni se sobrescribe su contraseña; conflicto con email CUSTOMER falla sin promoverlo | test_bootstrap_admin_idempotent, test_bootstrap_admin_conflict |
| FR-03 Autenticación | AC-03: credenciales válidas generan JWT; incorrectas 401; token ausente, alterado o vencido 401 | test_login, test_invalid_login, test_invalid_token |
| FR-04 Permisos | AC-04: ADMIN crea productos; CUSTOMER recibe 403; ADMIN no crea pedidos | test_role_permissions |
| FR-05 Producto | AC-05: producto válido devuelve 201 con UUID, precio y stock persistentes; datos inválidos 422 | test_create_product, test_invalid_product |
| FR-06 Catálogo | AC-06: ambos perfiles pueden listar productos y conocer stock | test_list_products |
| FR-07 Detalle | AC-07: UUID existente devuelve producto; inexistente 404 | test_get_product |
| FR-08 Pedido | AC-08: CUSTOMER crea pedido propio PENDING, vacío y total 0; 201 | test_create_order |
| FR-09 Agregar | AC-09: propietario añade producto existente con cantidad positiva; cantidad <= 0 rechazada, pedido confirmado 409; total recalculado | test_add_item, test_invalid_quantity, test_add_to_confirmed |
| FR-10 Consultas | AC-10: ADMIN lista todos; CUSTOMER lista propios y no accede a pedidos ajenos | test_list_orders_by_role, test_forbidden_order |
| FR-11 Confirmación | AC-11: pedido vacío, confirmado o sin stock devuelve 409; pedido válido cambia a CONFIRMED | test_confirm_empty, test_confirm_twice, test_insufficient_stock, test_confirm_order |
| FR-12 Inventario | AC-12: confirmación descuenta todos los productos en una transacción; si alguno falla no hay cambios parciales; concurrencia no genera stock negativo | test_stock_reduction, test_atomic_confirmation, test_concurrent_confirmation |
| FR-13 Total | AC-13: total es suma exacta de quantity * unit_price para todos los elementos | test_order_total |

Estado de todas las pruebas: pendientes; nombres orientativos. Registrar resultados reales durante TDD y vincularlos con commits.

## 6. Reglas de negocio originales y ubicación

| RN | Regla | Componente |
|---|---|---|
| RN-01 | Cantidad mayor que cero | OrderItem / Order; Pydantic como validación de frontera |
| RN-02 | Pedido no vacío para confirmar | Order |
| RN-03 | Stock suficiente | Product / coordinación por OrderService |
| RN-04 | Descontar stock al confirmar | Product y caso de uso transaccional |
| RN-05 | Confirmación única | Order |
| RN-06 | Total por precio y cantidad | Order / OrderItem |
| RN-07 | Propiedad del pedido | Aplicación y regla de acceso; nunca confiar en ID aportado como identidad |
| RN-08 | Administración solo ADMIN | Dependencias de autorización HTTP y política del caso de uso cuando corresponda |

## 7. Arquitectura

Adaptador HTTP (routers y schemas) -> casos de uso (services) -> dominio y puertos.
Los adaptadores de salida implementan puertos y usan SQLModel/PostgreSQL. El punto de composición conecta dependencias concretas; el dominio no importa FastAPI, SQLModel ni infraestructura.

- `app/main.py`: aplicación, lifespan, montaje de routers.
- `app/routes.py`: agrupa routers.
- `app/core/`: settings, sesión/engine, composición de UoW, seguridad compartida y bootstrap cuando corresponda.
- `app/modules/users/`: User, Role, repositorio, registro y persistencia.
- `app/modules/auth/`: caso de uso de autenticación, puertos de hashing/tokens, adaptadores JWT/Argon2, router y dependencias.
- `app/modules/products/`: Product, catálogo y repositorio.
- `app/modules/orders/`: Order/OrderItem, reglas, servicios, puertos y adaptadores de persistencia.
- Módulos: `domain/`, `domain/ports/`, `application/`, `schemas/`, `adapters/outbound/persistence/` cuando corresponda; routers y dependencies en raíz del módulo como referencia del curso.
- `tests/unit/`, `tests/application/`, `tests/integration/`: reglas puras, casos de uso con fakes y pruebas HTTP/BD.
- `alembic/`: generado por Alembic en la fase de persistencia.

No crear abstracciones vacías por obligación. La estructura exacta no está impuesta por el enunciado.

## 8. Confirmación atómica

1. Autenticar y autorizar CUSTOMER.
2. Abrir UoW y cargar el pedido con bloqueo de fila; verificar propietario, estado y que tenga elementos.
3. Cargar productos con bloqueo de filas en orden estable de UUID, dentro de la misma sesión/transacción.
4. Validar disponibilidad total y aplicar descuento de cada producto; marcar pedido CONFIRMED.
5. Persistir cambios y realizar un único commit. Ante error, rollback de todos los cambios.
6. Devolver respuesta después de confirmar la transacción.

La incorporación de elementos también debe bloquear/verificar el pedido en la misma transacción para evitar carreras con confirmación. El repositorio no hace commit autónomo; el límite pertenece al caso de uso. Verificar casos concurrentes en PostgreSQL real, no solo con fakes. `flush()` no equivale a `commit()`.

## 9. Seguridad y configuración

`POST /auth/token` recibe formulario OAuth2 con username (correo) y password. Devuelve access_token y token_type=bearer. JWT firmado con algoritmo configurado (propuesta HS256), sub=UUID de usuario, exp y role si se desea; verificar firma y expiración, cargar usuario actual desde BD y usar rol actual para autorización. No confiar en claims sin verificar. Hash Argon2; nunca registrar credenciales. Bootstrap ADMIN idempotente mediante variables de entorno, después de migraciones; no promover usuarios existentes silenciosamente.

Variables propuestas: POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, DATABASE_URL, JWT_SECRET_KEY, JWT_ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, ADMIN_EMAIL, ADMIN_PASSWORD. `.env.example` solo valores de ejemplo o placeholders. `.env` ignorado por Git. API y PostgreSQL en Compose; volumen nombrado para datos; healthcheck de PostgreSQL y arranque coordinado; migraciones antes del bootstrap. Documentar `docker compose down` frente a `down -v` (este último elimina datos).

## 10. Plan de trabajo de alto nivel

1. Inicializar Git, carpetas, README, AGENTS, memory, docs/PROMPTS y especificaciones.
2. Configuración mínima Docker/API/BD y prueba health; migraciones iniciales.
3. Users/Auth: registro, bootstrap, token, permisos.
4. Products: creación y consultas.
5. Orders: creación, consulta, agregar elementos, cálculo del total.
6. Confirmación, UoW, atomicidad, concurrencia y pruebas de regresión.
7. README final, demostración Swagger, persistencia tras reinicio, revisión de secretos y entrega GitHub.

Para cada funcionalidad: necesidad -> spec -> plan -> tasks -> test RED -> implementación mínima -> GREEN -> refactor -> verify -> commit. Mantener `docs/PROMPTS.md` y `memory.md` actualizados; no inventar evidencia.

## 11. Criterios de cierre

- Docker Compose construye y arranca API y PostgreSQL.
- Migraciones correctas, ADMIN inicial único, persistencia después de reiniciar.
- Todos los requisitos y RN verificados con Pytest; integración PostgreSQL para transacciones.
- Swagger permite demostrar registro, token, roles, catálogo, pedido, confirmación y stock.
- README con integrantes, ejecución, pruebas, variables, arquitectura y decisiones, autenticación, roles y bootstrap.
- AGENTS.md, memory.md, docs/PROMPTS.md, specs con spec/plan/tasks, Dockerfile, docker-compose.yml, requirements.txt, .env.example.
- GitHub accesible al docente, historial incremental y participación del equipo; sin secretos versionados.
- Cada integrante preparado para defender el sistema completo.
