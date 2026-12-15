# Memoria del proyecto

## 13 de diciembre de 2026 — Etapa 1 completada

El equipo aprobó los resultados de la etapa 0 y autorizó solo la etapa 1 en [P-003](docs/PROMPTS.md). Aprobó arquitectura, decisiones técnicas y plan, incluido Alembic, en [P-002](docs/PROMPTS.md). Se conservó la estructura existente y se actualizó la especificación previa. [AGENTS.md](AGENTS.md) recoge las convenciones de código en inglés y documentación en español.

## Decisiones vigentes

- Monolito hexagonal con users, auth, products y orders. Dominio Python puro, entrada FastAPI y persistencia síncrona SQLModel con PostgreSQL y Alembic.
- Correo único, OAuth2, JWT HS256, Argon2 y ADMIN inicial idempotente. Registro público solo CUSTOMER.
- UUID v4, UTC, dinero decimal, precio guardado al añadir y cantidades acumuladas. PENDING pasa a CONFIRMED una sola vez. No hay reservas.
- Una sola sesión y transacción para pedidos y productos. Bloquear primero el pedido y luego los productos por UUID. Confirmar todo o revertir todo. Agregar elementos también bloquea el pedido. Detalles en el [plan](specs/plan.md).

## Última verificación

T-01.01 a T-01.03 completadas. Ver [resultados y comandos](specs/tasks.md). Git excluye secretos y Docker limita el contexto. Se inició Docker Desktop y se construyó la imagen local con Python 3.12.16 en Linux. El Python local 3.15.2 no se modificó. Instalación e importaciones correctas. Starlette advierte sobre la futura retirada de soporte para httpx en TestClient. Mantener la dependencia aprobada hasta revisar las pruebas HTTP.

## Continuación

La plantilla [de entorno](.env.example) contiene tres secretos vacíos. Las comprobaciones usaron valores efímeros sin crear `.env`. Para el arranque futuro, copiar la plantilla a `.env` y completar los secretos. Compose deriva DATABASE_URL si queda vacía. PostgreSQL 17 usa volumen persistente y red interna. La API se publicará en 127.0.0.1:8000.

No iniciar la etapa 2 sin autorización. Sigue [T-02.01](specs/tasks.md). El destino de Uvicorn `app.main:app` aún no existe. Quedan pendientes el arranque HTTP, conexión a PostgreSQL, aislamiento de pruebas y migraciones. No se implementó lógica de negocio. No realizar commits ni pushes sin autorización expresa.

El enunciado local `proyecto_final.md` permanece sin seguimiento en Git. La entrega de la URL vence el 16 de diciembre de 2026 a las 11:59 p. m.
