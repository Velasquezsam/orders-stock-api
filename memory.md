# Memoria del proyecto

## 15 de diciembre de 2026 — Etapa 3 completada

El equipo aprobó la etapa 2 y autorizó exclusivamente las tareas de identidad y acceso en [P-005](docs/PROMPTS.md). Se mantienen las convenciones de [AGENTS.md](AGENTS.md).

## Decisiones vigentes

- Monolito hexagonal con users, auth, products y orders. Dominio Python puro, entrada FastAPI y persistencia síncrona SQLModel con PostgreSQL y Alembic.
- Correo único, OAuth2, JWT HS256, Argon2 y ADMIN inicial idempotente. Registro público solo CUSTOMER.
- UUID v4, UTC, dinero decimal, precio guardado al añadir y cantidades acumuladas. PENDING pasa a CONFIRMED una sola vez. No hay reservas.
- Una sola sesión y transacción para pedidos y productos. Bloquear primero el pedido y luego los productos por UUID. Confirmar todo o revertir todo. Agregar elementos también bloquea el pedido. Detalles en el [plan](specs/plan.md).

## Estado y verificación

POST /auth/register acepta email y password y devuelve solo id, email y role. POST /auth/token recibe el formulario OAuth2 con correo en username y contraseña en password. JWT HS256 con sub y exp. current_user consulta al usuario vigente. require_role aplica la política has_role. Para correos de ADMIN ocupados por CUSTOMER se interrumpe el arranque sin cambiar el rol.

Desarrollo en orders_stock con volumen persistente. Pruebas en orders_stock_test de db-test con almacenamiento temporal y credenciales generadas por proceso. El .env local está ignorado. La revisión 0002 crea users y se aplicó en ambas bases. El ADMIN se mantuvo único al reiniciar. La API está en http://127.0.0.1:8000/docs.

Regresión de 29 pruebas aprobadas en Docker. Continúa la advertencia de Starlette sobre HTTPX. Se corrigió la impresión de un token temporal de prueba en un fallo de Pytest. Usar el comando predeterminado de compose.test.yml con --assert=plain. Ver [evidencia RED y GREEN](specs/tasks.md).

## Continuación

Esperar autorización para T-04.01. Las comprobaciones HTTP de roles hasta ahora usan rutas exclusivas de las pruebas. Faltan la aplicación de permisos y las pruebas sobre las futuras rutas de productos y pedidos. No eliminar volúmenes persistentes ni realizar commits, merges o pushes sin autorización.

El enunciado local proyecto_final.md permanece sin seguimiento en Git. La entrega de la URL vence el 16 de diciembre de 2026 a las 11:59 p. m.
