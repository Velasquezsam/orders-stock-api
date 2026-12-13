# Memoria del proyecto

## 13 de diciembre de 2026 — Etapa 0 completada

El equipo aprobó arquitectura, decisiones técnicas y plan, incluido Alembic, en [P-002](docs/PROMPTS.md). Se conservó la estructura existente y se actualizó la especificación previa. [AGENTS.md](AGENTS.md) recoge las convenciones de código en inglés y documentación en español.

## Decisiones vigentes

- Monolito hexagonal con users, auth, products y orders. Dominio Python puro, entrada FastAPI y persistencia síncrona SQLModel con PostgreSQL y Alembic.
- Correo único, OAuth2, JWT HS256, Argon2 y ADMIN inicial idempotente. Registro público solo CUSTOMER.
- UUID v4, UTC, dinero decimal, precio guardado al añadir y cantidades acumuladas. PENDING pasa a CONFIRMED una sola vez. No hay reservas.
- Una sola sesión y transacción para pedidos y productos. Bloquear primero el pedido y luego los productos por UUID. Confirmar todo o revertir todo. Agregar elementos también bloquea el pedido. Detalles en el [plan](specs/plan.md).

## Última verificación

Revisión documental de los seis archivos, enlaces internos, diez rutas y correspondencia de los 13 requisitos y criterios con las tareas y las ocho reglas. Comprobación de diferencias con Git. Las pruebas de la [especificación](specs/spec.md) están planificadas. No se han ejecutado pruebas de aplicación, migraciones ni verificaciones de concurrencia.

## Continuación

La autorización cubre exclusivamente la etapa 0. El código Python, la instalación de dependencias y la configuración de Docker siguen pendientes. No realizar commits ni pushes sin autorización expresa.

Próximo paso al autorizar la etapa 1, [T-01.01](specs/tasks.md). Proteger secretos antes de crear un archivo de entorno real. El enunciado local `proyecto_final.md` permanece sin seguimiento en Git. La entrega de la URL vence el 16 de diciembre de 2026 a las 11:59 p. m.
