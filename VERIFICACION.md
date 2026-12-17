# Validación de la revisión final

Guía para reproducir la validación del proyecto. La copia ZIP utilizada para la prueba no incluía `.env`, tokens ni credenciales. La entrega real debe ser la URL de GitHub. La validación funcional fue aprobada el 16 de diciembre de 2026; consultar el registro al final y en `specs/tasks.md`.

## 1. Preparar entorno independiente (PowerShell)

Abrir esta carpeta en VS Code y Docker Desktop. Detener la versión anterior **sin borrar sus volúmenes** para liberar el puerto 8000. Si se usó el nombre de proyecto de las instrucciones anteriores:

```powershell
docker compose -p orders-stock-validation down
```

Si se inició con otro nombre, detener ese proyecto desde Docker Desktop. No ejecutar `down -v`. Crear `.env` desde `.env.example` y completar los cuatro secretos con valores privados distintos. También se puede copiar el `.env` anterior localmente y cambiar el secreto JWT para invalidar tokens antiguos; no subirlo a Git. Se utilizará un volumen independiente bajo el nombre `orders-stock-final` para no alterar los tres productos duplicados de la versión de prueba anterior.

## 2. Pruebas de regresión con PostgreSQL real

```powershell
docker compose -p orders-stock-final-test -f compose.test.yml run --build --rm tests
```

Esperar todas las pruebas aprobadas. El número previsto de casos de Pytest es 114. Si no pasa, conservar la salida y corregir antes de publicar. Las 37 pruebas de núcleo se aprobaron inicialmente en el entorno de asistencia. Posteriormente la suite completa de 114 pruebas se aprobó en Docker en la laptop de Daniela. El entorno de pruebas está separado de la aplicación.

```powershell
docker compose -p orders-stock-final-test -f compose.test.yml down
```

## 3. Arranque y migraciones

```powershell
docker compose -p orders-stock-final up -d --build --wait
docker compose -p orders-stock-final ps
docker compose -p orders-stock-final exec -T api alembic current
docker compose -p orders-stock-final exec -T api alembic check
```

Esperar ambos servicios healthy, `0005 (head)` y ninguna operación de migración pendiente. Abrir http://localhost:8000/docs. Si hay conflicto de puerto, detener la API anterior. Si se apunta a una base antigua con productos duplicados, la migración 0005 debe fallar sin borrar datos: usar el nuevo volumen; no hacer limpieza automática de datos reales.

## 4. Prueba funcional automática sobre la API levantada

```powershell
Get-Content -Raw .\scripts\verify_live.py | docker compose -p orders-stock-final exec -T api python -
```

El script usa credenciales ADMIN de la configuración del contenedor; no las muestra. Crea datos nuevos identificables como prueba, y comprueba registro, autenticación, permisos, duplicados, catálogo, propiedad, cantidades, pedido vacío, total, confirmación, stock insuficiente, descuento y confirmación única. Esperar `PRUEBA FUNCIONAL APROBADA` y guardar los UUID de producto y pedido que imprime. Puede repetirse porque usa nombres y correos únicos; deja datos de demostración en esta base de validación.

## 5. Persistencia después de recrear contenedores

```powershell
docker compose -p orders-stock-final down
docker compose -p orders-stock-final up -d --wait
```

Sustituir los dos marcadores por los UUID de la prueba anterior (sin los signos de marcador):

```powershell
Get-Content -Raw .\scripts\verify_live.py | docker compose -p orders-stock-final exec -T api python - --check PRODUCT_UUID ORDER_UUID
```

Esperar `VERIFICACION DE PERSISTENCIA APROBADA`: pedido CONFIRMED, total 76.50 y stock 7.

## 6. Trazabilidad para la entrega

| Enunciado | Implementación | Verificación |
|---|---|---|
| 5–7 usuarios, perfiles, UUID | users, auth, orders, products; migraciones 0002–0004 | test_register, test_tokens, test_roles, test_bootstrap, pruebas de UUID |
| 8–9 catálogo y pedidos | routers products/orders, casos de uso y repositorios | test_products, test_orders |
| RN-01 cantidad válida | OrderItem, ItemCreate | test_invalid_quantity |
| RN-02 pedido no vacío | Order.ensure_confirmable | test_confirm_empty |
| RN-03 stock suficiente | Product.deduct_stock, confirm_order | test_insufficient_stock |
| RN-04 descuento y atomicidad | confirm_order, repositorios SQL | test_confirm_order, test_atomic_confirmation, test_competing_orders |
| RN-05 confirmación única | Order, bloqueo del pedido | test_confirm_order, test_concurrent_confirmation |
| RN-06 total | Order.total, Decimal | test_persisted_total |
| RN-07 propiedad | _accessible, dependencias HTTP | test_cannot_read_foreign_order, test_item_permissions, test_confirm_permissions |
| RN-08 ADMIN | create_product, require_role | test_customer_cannot_create_product, test_create_product_checks_role_without_http |
| 11–14 seguridad, PostgreSQL, FastAPI, hexagonal | app/core, app/modules, alembic | suite, smoke, alembic check, revisión de código |
| 15–19 SDD, TDD, prompts, memoria | specs, docs/PROMPTS.md, memory.md, AGENTS.md | revisar evidencias reales, conservar historial |
| 20–21 Git y entrega | fuera de la copia ZIP | verificar commits, acceso docente y entregar URL |
| 22–23 Docker y documentación | Dockerfile, Compose, README, .env.example | construcción y arranque; verificar nombres de integrantes |
| 24–26 demostración y defensa | README, Swagger, pruebas | ensayo en laptop y comprensión individual |
| Mejora adicional FR-14 | 0005, ProductRepository, create_product | test_duplicate_product_name, test_concurrent_duplicate_product |

Al terminar, anotar resultados reales en `specs/tasks.md` y `memory.md`. Revisar el historial Git por secretos, comprobar que `.env` esté ignorado y que los integrantes sean correctos. La revisión de un ZIP no permite certificar historial, contribuciones ni acceso del profesor. No hacer commits que atribuyan pruebas o acciones que no hayan sucedido. El profesor no exige una cantidad mínima de commits.

## Verificación integral en la laptop de Daniela — 16 de diciembre de 2026

Resultados de las ejecuciones reales compartidas por Daniela Silva después de validar el ZIP final, con Docker Desktop y PostgreSQL 17:

- Suite completa: `114 passed, 1 warning in 9.01s`. Sin fallos. La advertencia es de deprecación de Starlette TestClient/HTTPX; no impidió las pruebas.
- Compose: API y PostgreSQL en estado `healthy`; la API escucha en 127.0.0.1:8000.
- Alembic: `0005 (head)` y `No new upgrade operations detected.`
- Script HTTP: `PRUEBA FUNCIONAL APROBADA`. Se comprobaron autenticación, registro, permisos, tres rechazos de duplicados, las ocho reglas RN y las respuestas de error previstas.
- Persistencia: después de `down` sin `-v` y `up -d --wait`, el script devolvió `VERIFICACION DE PERSISTENCIA APROBADA`, con el pedido confirmado y stock 7.

Comandos reproducibles (PowerShell, desde la raíz):

```powershell
docker compose -p orders-stock-final-test -f compose.test.yml run --build --rm tests
docker compose -p orders-stock-final ps
docker compose -p orders-stock-final exec -T api alembic current
docker compose -p orders-stock-final exec -T api alembic check
Get-Content -Raw .\scripts\verify_live.py | docker compose -p orders-stock-final exec -T api python -
docker compose -p orders-stock-final down
docker compose -p orders-stock-final up -d --wait
Get-Content -Raw .\scripts\verify_live.py | docker compose -p orders-stock-final exec -T api python - --check PRODUCT_UUID ORDER_UUID
```

En la última línea se sustituyen los marcadores por los UUID que imprime el script. Las pruebas de integración de confirmación, rollback, concurrencia, catálogo y persistencia quedan aprobadas dentro de la regresión de 114 casos. No se atribuye al historial Git un ciclo RED/GREEN que no se haya realizado en él: los RED previos se observaron en el entorno de asistencia, y la regresión final en la laptop. Quedan pendientes la revisión del historial por secretos, la publicación, la comprobación de acceso docente y la preparación de la defensa.
