# Especificación técnica — API de gestión de pedidos y stock

Diseño aprobado el 13 de diciembre de 2026. Implementación de las funcionalidades principales preparada; evidencias y pendientes en tasks.md. Fuente local del curso, `proyecto_final.md`, secciones 1–27. Los identificadores FR y AC son internos. RN-01 a RN-08 conservan la numeración del profesor.

## 1. Alcance y actores

La empresa necesita un catálogo con existencias persistentes y pedidos que descuenten inventario una sola vez. El ADMIN administra el alta de productos y consulta todos los pedidos. El CUSTOMER se registra, consulta el catálogo y opera únicamente sobre sus pedidos. Ambos se autentican. Solo el registro y la obtención de tokens son públicos dentro del contrato funcional.

El enunciado exige un backend REST con FastAPI, PostgreSQL, OAuth2 y JWT, Docker Compose, arquitectura hexagonal, SDD, TDD y trabajo incremental en Git/GitHub. El equipo eligió SQLModel y Alembic. Quedan fuera del alcance las interfaces gráficas, pagos, facturación, envíos, nube, gestión completa de usuarios, recuperación de contraseñas y verificación de correo.

## 2. Decisiones de comportamiento

- El correo normalizado es único y sirve de identificador de inicio de sesión. Solo existen ADMIN y CUSTOMER. El registro no acepta un perfil.
- El servidor genera UUID v4 para las cuatro entidades y registra fechas UTC. Las claves foráneas también son UUID.
- Precio positivo con dos decimales, stock inicial entero no negativo y cantidades enteras positivas. La aritmética usa `Decimal` y la persistencia usa `NUMERIC`.
- El pedido nace vacío en PENDING. Solo admite agregar elementos y confirmar en ese estado. CONFIRMED es definitivo.
- Agregar no reserva ni descuenta existencias. Se guarda el precio unitario al incorporar el producto por primera vez. Repetirlo acumula cantidad sin cambiar ese precio. El servidor recalcula el total.
- Mejora de catálogo propuesta el 16 de diciembre: nombre único sin distinguir mayúsculas/minúsculas ni espacios exteriores; máximo 200 caracteres. Los acentos y espacios interiores distinguen nombres. No es una RN obligatoria del profesor.
- No hay edición manual de inventario ni otras operaciones CRUD fuera del contrato.

## 3. Modelo de datos

| Entidad | Campos | Restricciones |
|---|---|---|
| User | id UUID, email, password_hash, role | email UNIQUE; ADMIN/CUSTOMER |
| Product | id UUID, name, description opcional, price, stock | price > 0, stock >= 0; name_key generado y UNIQUE (migración 0005) |
| Order | id UUID, customer_id UUID, created_at, status, total | FK users; PENDING/CONFIRMED; total >= 0 |
| OrderItem | id UUID, order_id UUID, product_id UUID, quantity, unit_price | FK orders/products; quantity > 0; UNIQUE(order_id, product_id) |

Relaciones: User 1:N Order; Order 1:N OrderItem; Product 1:N OrderItem. OrderItem materializa la relación N:M entre pedidos y productos. No se guardan contraseñas en claro ni tokens de acceso en tablas. Las restricciones de PostgreSQL complementan, no sustituyen, las reglas del dominio.

## 4. Contrato HTTP

| Método y ruta | Permiso | Éxito | Errores esperados |
|---|---|---|---|
| POST /auth/register | Público | 201 | 409 email duplicado, 422 datos inválidos |
| POST /auth/token | Público | 200 | 401 credenciales inválidas, 422 formulario inválido |
| POST /products | ADMIN | 201 | 401, 403, 409 nombre duplicado, 422 |
| GET /products | ADMIN/CUSTOMER | 200 | 401 |
| GET /products/{id} | ADMIN/CUSTOMER | 200 | 401, 404, 422 |
| POST /orders | CUSTOMER | 201 | 401, 403 |
| GET /orders | ADMIN: todos; CUSTOMER: propios | 200 | 401 |
| GET /orders/{id} | ADMIN: todos; CUSTOMER: propios | 200 | 401, 403, 404, 422 |
| POST /orders/{id}/items | CUSTOMER propietario | 200 | 401, 403, 404, 409, 422 |
| POST /orders/{id}/confirm | CUSTOMER propietario | 200 | 401, 403, 404, 409, 422 |

Disponibilidad de stock incluida en GET /products y GET /products/{id}. 401: autenticación ausente o inválida; 403: identidad válida sin permiso; 404: recurso inexistente; 409: conflicto de estado o duplicado; 422: validación de entrada. No exponer password_hash en las respuestas. No aceptar customer_id, total, role ni status del cliente cuando los determina el servidor.

El registro recibe `email` y `password`. El formulario OAuth2 usa `username` (correo) y `password`. Devuelve `access_token` y `token_type=bearer`. Las operaciones protegidas requieren `Authorization: Bearer <token>`. El alta de productos recibe `name`, `description` opcional, `price` y `stock`. Agregar un elemento requiere `product_id` y `quantity`. Crear y confirmar pedidos no requiere datos de negocio adicionales.

## 5. Requisitos y criterios de aceptación

Cada fila describe un resultado observable. Las pruebas indicadas son previstas. El [registro de tareas](tasks.md) conecta cada criterio con su etapa y la evidencia de ejecución futura.

| FR | Criterio de aceptación (AC) | Prueba planificada |
|---|---|---|
| FR-01 Registro | AC-01: registro válido crea CUSTOMER y devuelve 201; contraseña hasheada; email duplicado 409; rol ADMIN explícito devuelve 422 | test_register_customer, test_register_duplicate, test_register_rejects_invalid_input |
| FR-02 ADMIN inicial | AC-02: con variables válidas y sin usuario inicial se crea ADMIN; al reiniciar no se duplica ni se sobrescribe su contraseña; conflicto con email CUSTOMER falla sin promoverlo | test_bootstrap_admin_idempotent, test_bootstrap_admin_conflict |
| FR-03 Autenticación | AC-03: credenciales válidas generan JWT; incorrectas 401; token ausente, alterado o vencido 401, igual que un usuario inexistente | test_login, test_invalid_login, test_invalid_token |
| FR-04 Permisos | AC-04: ADMIN crea productos; CUSTOMER recibe 403; ADMIN recibe 403 al crear, agregar o confirmar pedidos | test_role_permissions |
| FR-05 Producto | AC-05: producto válido devuelve 201 con UUID, precio y stock persistentes; datos inválidos 422 | test_create_product, test_invalid_product |
| FR-06 Catálogo | AC-06: ambos perfiles pueden listar productos y conocer stock | test_list_products |
| FR-07 Detalle | AC-07: UUID existente devuelve producto; inexistente 404 | test_get_product |
| FR-08 Pedido | AC-08: CUSTOMER crea pedido propio PENDING, vacío y total 0; 201 | test_create_order |
| FR-09 Agregar | AC-09: propietario añade producto existente con cantidad positiva; cantidad <= 0 rechazada, pedido confirmado 409; repetir acumula cantidad y conserva precio, total recalculado sin descontar stock | test_repeat_product, test_invalid_quantity, test_add_to_confirmed |
| FR-10 Consultas | AC-10: ADMIN lista todos; CUSTOMER lista propios y recibe 403 al consultar, agregar o confirmar en pedidos ajenos | test_list_by_role, test_cannot_read_foreign_order, test_item_permissions, test_confirm_permissions |
| FR-11 Confirmación | AC-11: pedido vacío, confirmado o sin stock devuelve 409; pedido válido cambia a CONFIRMED | test_confirm_empty, test_insufficient_stock, test_confirm_order |
| FR-12 Inventario | AC-12: confirmación descuenta todos los productos en una transacción; si alguno falla no hay cambios parciales; concurrencia no genera stock negativo ni doble descuento | test_confirm_order, test_atomic_confirmation, test_concurrent_confirmation, test_competing_orders, test_add_during_confirmation |
| FR-13 Total | AC-13: total es suma exacta de quantity * unit_price para todos los elementos | test_persisted_total |
| FR-14 (adicional) Catálogo sin duplicados | AC-14: repetir nombre exacto, con mayúsculas o espacios exteriores devuelve 409; dos altas concurrentes producen 201 y 409 | test_duplicate_product_rejected_by_use_case, test_duplicate_product_name, test_concurrent_duplicate_product |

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
| RN-08 | Administración solo ADMIN | Caso de uso de creación y autorización HTTP |

## 7. Escenarios críticos de aceptación

- **AC-11 y AC-12, fallo parcial.** Dado un pedido que solicita dos teclados y dos monitores con existencias de diez y uno, al confirmar se obtiene 409. Quedan diez teclados y un monitor. El pedido sigue PENDING. Un fallo de persistencia durante el descuento también debe revertir todos los cambios.
- **AC-12, competencia por stock.** Dados dos pedidos que solicitan la última unidad, al confirmarlos en paralelo solo uno obtiene 200. El otro recibe 409 y permanece PENDING. El stock final es cero.
- **AC-11 y AC-12, mismo pedido.** Dos confirmaciones simultáneas de un pedido válido producen un 200 y un 409, con un solo descuento.
- **AC-09 y AC-12, edición simultánea.** Si se agrega primero, la confirmación considera el elemento. Si se confirma primero, agregar devuelve 409. Ningún elemento queda confirmado sin su descuento.
- **AC-13, exactitud.** Dos unidades a 10,25 y tres a 0,10 producen un total de 20,80.

La confirmación exige una única transacción compartida por los repositorios de pedidos y productos. El [plan técnico](plan.md) establece cómo se garantiza la atomicidad.

## 8. Condiciones de entrega

Verificar construcción con Compose, migraciones, persistencia tras reinicio, permisos, autenticación, pruebas y ausencia de secretos. El README debe permitir reproducir la demostración. El equipo de dos o tres integrantes entregará la URL de GitHub accesible al docente a más tardar el **16 de diciembre de 2026 a las 11:59 p. m.** La defensa individual es obligatoria. Cada integrante debe poder explicar toda la solución.
