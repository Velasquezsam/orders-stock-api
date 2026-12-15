# Memoria del proyecto

## 14 de diciembre de 2026 — Etapa 2 completada

El equipo aprobó la etapa 1 y autorizó solo infraestructura en [P-004](docs/PROMPTS.md). Siguen vigentes las convenciones de [AGENTS.md](AGENTS.md).

## Decisiones vigentes

- Monolito hexagonal con users, auth, products y orders. Dominio Python puro, entrada FastAPI y persistencia síncrona SQLModel con PostgreSQL y Alembic.
- Correo único, OAuth2, JWT HS256, Argon2 y ADMIN inicial idempotente. Registro público solo CUSTOMER.
- UUID v4, UTC, dinero decimal, precio guardado al añadir y cantidades acumuladas. PENDING pasa a CONFIRMED una sola vez. No hay reservas.
- Una sola sesión y transacción para pedidos y productos. Bloquear primero el pedido y luego los productos por UUID. Confirmar todo o revertir todo. Agregar elementos también bloquea el pedido. Detalles en el [plan](specs/plan.md).

## Última verificación

[Resultados y comandos](specs/tasks.md) de T-02.01 y T-02.02 en Docker con Python 3.12.16 y PostgreSQL 17.12. Tres pruebas aprobadas. TestClient funciona con HTTPX 0.29.0. Starlette recomienda httpx2 y mantiene una advertencia de obsolescencia. Revisar al actualizar las dependencias.

El .env local está ignorado y fuera de la imagen. La plantilla requiere cuatro secretos distintos. Compose deriva DATABASE_URL. Desarrollo usa orders_stock con volumen persistente. El proyecto orders-stock-test usa db-test con orders_stock_test en memoria temporal y clave independiente. Detener esa base descarta sus datos temporales.

La imagen aplica Alembic antes de Uvicorn. La revisión 0001 establece el punto de partida. FastAPI comprueba la conexión al iniciar y dispone de un proveedor de sesiones SQLModel. Documentación en http://127.0.0.1:8000/docs.

## Continuación

Sigue T-03.01 cuando se autorice la etapa 3. Registrar entonces los modelos de persistencia en los metadatos de Alembic y añadir su migración. Aún no existen usuarios, autenticación ni tablas de negocio. No eliminar volúmenes persistentes ni realizar commits, merges o pushes sin autorización.

El enunciado local proyecto_final.md permanece sin seguimiento en Git. La entrega de la URL vence el 16 de diciembre de 2026 a las 11:59 p. m.
