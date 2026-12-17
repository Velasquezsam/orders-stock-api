# Memoria del proyecto

## 16 de diciembre de 2026 — Etapa 6 y mejora de catálogo verificadas en Docker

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

Registro histórico de la etapa 5: regresión en Docker con 85 pruebas aprobadas y la advertencia conocida de Starlette sobre HTTPX. Ver [evidencia de TDD](specs/tasks.md). Usar el comando predeterminado de compose.test.yml con --assert=plain. En db-test, orders_stock_test está en 0004 (head). Se verificó la reversión en otra base temporal.

En la etapa 5, desarrollo seguía activo con la imagen anterior en 0003. Para publicar las rutas locales y aplicar 0004, reconstruir con `docker compose up -d --build --wait`. El archivo .env continúa ignorado.

## Etapa 6

Se añadió POST /orders/{id}/confirm. El CUSTOMER propietario puede confirmar una única vez si hay elementos y stock suficiente. Order valida estado y contenido; Product devuelve una entidad con el stock descontado; el caso de uso bloquea pedido y productos en orden UUID y valida todos antes de escribir. Ambos adaptadores de persistencia comparten la sesión. El router confirma la transacción una vez o revierte ante cualquier excepción. El total y el precio unitario no cambian. Se mantiene Alembic 0004, sin migraciones nuevas.

Verificación observada en el entorno de asistencia: 14 pruebas nuevas del núcleo fallaron en RED por funcionalidad ausente y 36 pruebas de dominio/aplicación pasaron en GREEN; compilación Python sin errores. Ocho pruebas HTTP nuevas preparadas (incluyen atomicidad y concurrencia). No se dispone de Docker ni PostgreSQL en ese entorno; los resultados de integración y regresión completa deben obtenerse en la laptop. README completado. Ver [tareas](specs/tasks.md) y [prompts](docs/PROMPTS.md).

## Auditoría posterior y mejora de catálogo

Se detectó en la demostración del equipo que POST /products permitía nombres repetidos. Se añadió FR-14 / AC-14 como mejora, no requisito del profesor: nombre único por comparación sin mayúsculas/minúsculas ni espacios exteriores, máximo 200 caracteres. El esquema actual previsto es 0005. No se modifican ni borran filas existentes; si la base anterior tiene duplicados, usar un volumen nuevo para validar.

RED observado: 1 fallo esperado en la prueba de duplicado del caso de uso. GREEN observado: 37 pruebas de dominio/aplicación aprobadas; compilación sin errores. Se añadieron pruebas HTTP de duplicados concurrentes y variantes, persistencia de confirmación y un healthcheck de la API. El script de prueba funcional está en scripts/verify_live.py. No se ejecutaron pruebas de integración en esta revisión. Ver VERIFICACION.md para comandos exactos.

## Verificación final en la laptop del equipo

Daniela ejecutó el ZIP final el 16 de diciembre de 2026: 114 pruebas aprobadas en 9,01 s, una advertencia de deprecación y cero fallos. API y PostgreSQL healthy, Alembic 0005 (head) sin diferencias. El script HTTP aprobó todas sus comprobaciones, incluyendo las ocho RN y el rechazo de productos duplicados. Tras recrear los contenedores sin eliminar el volumen, la prueba de persistencia confirmó pedido CONFIRMED y stock 7. Ver comandos y evidencia en [tasks.md](specs/tasks.md).

## Continuación

1. Revisar los cambios e incorporarlos al repositorio con commits por funcionalidad, conservando el historial previo y la atribución real.
2. Verificar ausencia de secretos versionados e historial, integrantes, acceso del docente y URL de entrega antes del 16 de diciembre de 2026 a las 11:59 p. m.
3. Preparar el ensayo y la defensa individual de toda la solución.

No eliminar volúmenes persistentes ni realizar commits, merges o pushes sin autorización.
