# Memoria del proyecto

## 16 de diciembre de 2026 — Etapa 5 completada

Se implementó la gestión de pedidos en la rama orders según [P-007](docs/PROMPTS.md). Se mantienen las convenciones de [AGENTS.md](AGENTS.md).

## Decisiones vigentes

- Monolito hexagonal con users, auth, products y orders. Dominio Python puro, entrada FastAPI y persistencia síncrona SQLModel con PostgreSQL y Alembic.
- Correo único, OAuth2, JWT HS256, Argon2 y ADMIN inicial idempotente. Registro público solo CUSTOMER.
- UUID v4, UTC, dinero decimal, precio guardado al añadir y cantidades acumuladas. PENDING pasa a CONFIRMED una sola vez. No hay reservas.
- Una sola sesión y transacción para pedidos y productos. Bloquear primero el pedido y luego los productos por UUID. Confirmar todo o revertir todo. Agregar elementos también bloquea el pedido. Detalles en el [plan](specs/plan.md).

## Estado y verificación

POST /auth/register acepta email y password y devuelve solo id, email y role. POST /auth/token recibe el formulario OAuth2 con correo en username y contraseña en password. JWT HS256 con sub y exp. current_user consulta al usuario vigente. require_role aplica la política has_role. Para correos de ADMIN ocupados por CUSTOMER se interrumpe el arranque sin cambiar el rol.

POST /products requiere ADMIN en la dependencia HTTP y en el caso de uso. GET /products y GET /products/{id} admiten ADMIN y CUSTOMER. Devuelven stock y precio como cadena decimal de dos posiciones. El dominio usa Decimal y stock entero no negativo. La persistencia usa NUMERIC(18,2) e INTEGER. No hay modificación manual de stock.

POST /orders crea un pedido PENDING del CUSTOMER autenticado. GET /orders y GET /orders/{id} permiten al ADMIN leer todos y al CUSTOMER solo los propios. POST /orders/{id}/items bloquea el pedido antes de leer sus elementos. Solo el propietario puede agregar cantidades enteras positivas. Se acumulan por producto, conservando el precio unitario inicial. Se persisten elementos y total Decimal en una sola transacción sin reservar ni descontar stock.

Regresión en Docker con 85 pruebas aprobadas y la advertencia conocida de Starlette sobre HTTPX. Ver [evidencia de TDD](specs/tasks.md). Usar el comando predeterminado de compose.test.yml con --assert=plain. En db-test, orders_stock_test está en 0004 (head). Se verificó la reversión en otra base temporal.

Desarrollo sigue activo con la imagen anterior en 0003. Para publicar las rutas locales y aplicar 0004, reconstruir con `docker compose up -d --build --wait`. El archivo .env continúa ignorado.

## Continuación

Esperar autorización para T-06.01. No se implementó la confirmación. CONFIRMED solo se preparó como dato de prueba para verificar la prohibición de editar. No eliminar volúmenes persistentes ni realizar commits, merges o pushes sin autorización. La entrega de la URL vence el 16 de diciembre de 2026 a las 11:59 p. m.
