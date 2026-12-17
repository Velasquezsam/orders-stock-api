# Tareas por etapa

Seguir el [plan](plan.md) en orden. Cada etapa depende de la anterior. Dentro de cada etapa avanzar en el orden indicado. Las referencias FR y AC remiten a las pruebas previstas en la [especificación](spec.md). Cada tarea funcional incluye RED, GREEN, refactorización cuando corresponda y regresión. Marcarla solo con evidencia real.

## Etapa 0 — Documentación

- [x] T-00.01 Revisar enunciado, estructura y especificación previa. Registrar la aprobación del diseño.
- [x] T-00.02 Preparar los seis documentos y comprobar cobertura de FR, AC y RN.

## Etapa 1 — Entorno

- [x] T-01.01 Proteger secretos y archivos locales con reglas de exclusión. Verificar que se ignora `.env` y se conserva `.env.example` con marcadores.
- [x] T-01.02 Validar versiones en Python 3.12 y preparar dependencias reproducibles. Comprobar instalación en entorno limpio.
- [x] T-01.03 Preparar Dockerfile y Compose para API y PostgreSQL con volumen y comprobación de disponibilidad. Validar configuración y construcción.

## Etapa 2 — Infraestructura

- [x] T-02.01 Probar configuración, arranque de FastAPI y conexión a PostgreSQL. Aislar la base de pruebas.
- [x] T-02.02 Inicializar Alembic y comprobar migraciones desde cero. Incorporar las tablas, claves UUID y restricciones con cada módulo durante las etapas 3 a 5.

## Etapa 3 — Usuarios y autenticación

- [x] T-03.01 · FR-01 / AC-01 · Probar registro, hash, correo duplicado y rechazo de perfil explícito.
- [x] T-03.02 · FR-02 / AC-02 · Probar alta inicial, reinicio sin cambios y conflicto con CUSTOMER.
- [x] T-03.03 · FR-03 / AC-03 · Probar formulario OAuth2, JWT válido y errores de credenciales, firma, vencimiento e identidad.
- [x] T-03.04 · FR-04 / AC-04 · RN-08 · Probar permisos por rol con dobles. Completar las pruebas HTTP al incorporar cada ruta.

## Etapa 4 — Catálogo

- [x] T-04.01 · FR-05 / AC-05 y FR-04 / AC-04 · RN-08 · Comprobar creación por ADMIN, rechazo de CUSTOMER, precio, stock y persistencia.
- [x] T-04.02 · FR-06 / AC-06 y FR-07 / AC-07 · Probar listado y detalle con stock para ambos roles, token ausente y producto inexistente.

## Etapa 5 — Pedidos y elementos

- [x] T-05.01 · FR-08 / AC-08 · RN-07 · Crear pedido vacío para el usuario autenticado. Verificar UUID, fecha UTC, estado y total.
- [x] T-05.02 · FR-10 / AC-10 · RN-07 · Probar listado y detalle con ADMIN y dos clientes. Verificar aislamiento de pedidos.
- [x] T-05.03 · FR-09 / AC-09 · RN-01, RN-07 · Agregar elementos solo a pedidos propios pendientes. Probar cero, negativos, producto repetido, precio conservado y stock intacto.
- [x] T-05.04 · FR-13 / AC-13 · RN-06 · Verificar suma decimal exacta con varios productos y cantidades acumuladas.

## Etapa 6 — Confirmación e inventario

- [x] T-06.01 · FR-11 / AC-11 · RN-02, RN-03, RN-05, RN-07 · Probar pedido vacío, faltantes, repetición, acceso ajeno y confirmación válida.
- [x] T-06.02 · FR-12 / AC-12 · RN-03, RN-04 · Compartir una única transacción entre ambos repositorios. Verificar descuento exacto y reversión total ante fallo después de una escritura.
- [x] T-06.03 · FR-12 / AC-12 y FR-09 / AC-09 · RN-03, RN-04, RN-05 · Ejecutar en PostgreSQL los tres escenarios concurrentes de la sección 7 de la especificación. Comprobar respuestas y estado persistido.

- [x] T-06.04 · FR-14 / AC-14 (mejora adicional) · Evitar duplicados de catálogo, incluyendo altas simultáneas. Núcleo, migración 0005 y pruebas HTTP verificados.

## Etapa 7 — Verificación integral

- [x] T-07.01 Ejecutar pruebas unitarias, de aplicación y de integración. Revisar todos los AC y permisos HTTP, incluidos los intentos de ADMIN de operar pedidos y de CUSTOMER de acceder a pedidos ajenos.
- [ ] T-07.02 Construcción, migraciones, reinicio persistente y ADMIN inicial verificados. Pendiente revisión final de archivos e historial en busca de secretos.

## Etapa 8 — Entrega y defensa

- [x] T-08.01 (README y seguimiento conciliados con resultados reales; confirmar integrantes antes de publicar) Completar README con propósito, integrantes, requisitos, ejecución, pruebas, variables, arquitectura, decisiones, autenticación, roles y ADMIN inicial. Conciliar memoria, prompts y resultados.
- [ ] T-08.02 Ensayar en la laptop del equipo registro, autenticación, catálogo, pedido, confirmación, stock, persistencia y pruebas. Preparar a cada integrante para explicar la solución completa.
- [ ] T-08.03 Revisar historial y participación del equipo, acceso del docente y entrega de URL GitHub dentro del plazo. Respetar la autorización requerida para commits y pushes.

## Registro de verificación

Para cada tarea funcional añadir una entrada con ID, prueba o comando, fallo RED observado, resultado GREEN y regresión tras refactorización. Vincular el commit cuando exista. Las verificaciones documentales de la etapa 0 están en [memoria](../memory.md). Las verificaciones de cada etapa se detallan a continuación.

### Etapa 1 — 13 de diciembre de 2026

- T-01.01 — Antes de configurar las exclusiones, Git no ignoraba los archivos locales. Con `git check-ignore --no-index` se comprobó la exclusión de `.env`, variantes, claves y entorno virtual. La plantilla raíz está versionada con secretos vacíos. En la imagen, `find /srv -type f` solo devolvió requirements.txt.
- T-01.02 — Instalación limpia en `python:3.12-slim` (3.12.16), resolución de versiones con `pip freeze` y reinstalación desde requirements.txt durante la construcción. `pip check` sin conflictos. Importaciones correctas en un contenedor sin red. Starlette advierte que el uso de httpx con TestClient está obsoleto. Revisar compatibilidad al preparar las pruebas HTTP.
- T-01.03 — Con secretos temporales en el proceso, `docker compose --env-file .env.example config --quiet` y `docker compose --env-file .env.example build api` finalizaron correctamente. Se verificó la URL interna, el volumen y la dependencia de salud. Compose rechazó por separado la ausencia de POSTGRES_PASSWORD, JWT_SECRET_KEY y ADMIN_PASSWORD. Imagen ejecutada con UID 10001 para inspección. No se inició la aplicación ni la base de datos.

### Etapa 2 — 14 de diciembre de 2026

- T-02.01 RED — Dos fallos por ausencia de app.main y app.core.database. GREEN — Dos pruebas pasaron. TestClient obtuvo 200 en /openapi.json y la sesión consultó orders_stock_test y cerró su transacción. El contenedor de desarrollo consultó orders_stock en PostgreSQL 17.12.
- T-02.02 RED — Alembic falló por ausencia de script_location. GREEN — Se verificaron cero tablas públicas en la base aislada y dos ejecuciones de upgrade head alcanzaron 0001. Regresión con tres pruebas aprobadas y una advertencia de Starlette sobre HTTPX. Se conserva HTTPX porque TestClient funciona con las versiones fijadas.
- Desarrollo — Alembic confirmó 0001 (head) sin cambios pendientes. Tras reiniciar la API, /docs devolvió 200 y la única tabla pública siguió siendo alembic_version. Se comprobó que .env queda fuera de Git y de /srv.

Comandos con el entorno local configurado

```powershell
docker compose up -d --build --wait
docker compose ps
docker compose exec -T api alembic current
docker compose exec -T api alembic check
docker compose -p orders-stock-test -f compose.test.yml run --build --rm tests
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/openapi.json).StatusCode
```

### Etapa 3 — 15 de diciembre de 2026

Pruebas por archivo con Pytest en el servicio tests de compose.test.yml. El ciclo RED usó respuestas o estados observados antes de implementar cada comportamiento. La falta inicial de una importación de Role durante la implementación de T-03.02 se corrigió y queda fuera de la evidencia RED.

| Tarea | RED | GREEN |
|---|---|---|
| T-03.01 · FR-01 | 5 fallos por HTTP 404 en lugar de 201, 409 o 422 | 5 pruebas de registro, UUID v4, Argon2id, correo normalizado único, campos inválidos y rol prohibido |
| T-03.02 · FR-02 | 2 fallos, faltaba el ADMIN y el conflicto no interrumpía el arranque | 2 pruebas de idempotencia, conservación de hash e identidad y rechazo de ascenso |
| T-03.03 · FR-03 | 12 fallos, faltaba la ruta de token y la dependencia permitía credenciales inválidas. El caso sin token ya pasaba | 13 pruebas de formulario, credenciales, firma, algoritmo, vencimiento, claims e identidad |
| T-03.04 · FR-04 · RN-08 | 3 fallos por 200 en lugar de 403, 2 accesos válidos ya pasaban | 5 pruebas iniciales. Tras separar política pura y adaptador, 4 combinaciones de rol y 2 pruebas HTTP con rutas exclusivas de prueba |

En un fallo RED, la introspección de Pytest reprodujo un JWT efímero de prueba. Se separó la petición de la aserción y el comando predeterminado usa `--assert=plain`. Las claves de prueba se generan de nuevo por proceso. Uvicorn omite el registro de acceso y el motor oculta parámetros SQL.

Regresión en Docker con Python 3.12 y PostgreSQL aislado, 29 pruebas aprobadas dos veces. Última ejecución en 2,87 s con una advertencia de Starlette sobre HTTPX. Alembic 0002 en ambos entornos, sin operaciones pendientes. Se revisaron PK UUID, correo único y restricción de rol. Tras reiniciar la API, un ADMIN y autenticación HTTP 200. OpenAPI contiene solo las dos rutas de auth.

```powershell
docker compose -p orders-stock-test -f compose.test.yml run --build --rm tests
docker compose -p orders-stock-test -f compose.test.yml run --rm tests alembic check
docker compose exec -T api alembic current
docker compose exec -T api alembic check
```

Integrar la política de permisos en los casos de uso y rutas reales de las etapas 4 a 6 al implementarlos.

### Etapa 4 — 15 de diciembre de 2026

| Tarea y criterios | RED observado | GREEN observado |
|---|---|---|
| T-04.01 · FR-04/AC-04, FR-05/AC-05, RN-08 | 11 pruebas HTTP fallaron porque faltaba el alta. Otras 10 fallaron al aceptar valores inválidos y permitir crear sin ADMIN en el caso de uso. | 21 aprobadas. Se comprobó el UUID v4 y se leyó el precio y stock desde una conexión distinta tras la creación. |
| T-04.02 · FR-06/AC-06, FR-07/AC-07 | 7 fallos de consulta al faltar las rutas autenticadas. | 18 pruebas HTTP de productos aprobadas, incluidas las 7 nuevas para ambos roles, stock, ausencia de token, UUID inválido y producto inexistente. |

REFACTOR — Se sustituyó la captura genérica de PermissionError por ProductCreationForbidden, se conservó la ruta {id} usando product_id internamente y se reflejaron límites de entrada en el esquema HTTP. La regresión en Docker arrojó 57 pruebas aprobadas en 4,51 s, incluidas las 29 anteriores. Persiste la advertencia de Starlette sobre HTTPX.

Alembic generó la revisión 0003 a partir de los metadatos. Se revisó y simplificó el DDL. PostgreSQL confirmó PK UUID, descripción opcional, NUMERIC(18,2), stock entero y restricciones de precio positivo y stock no negativo. En una base temporal aparte se verificó la secuencia desde cero hasta 0003, reversión a 0002 y regreso a 0003. Sin diferencias de esquema. Desarrollo quedó detenido y sin cambios durante la etapa.

```powershell
docker compose -p orders-stock-test -f compose.test.yml run --build --rm tests
docker compose -p orders-stock-test -f compose.test.yml run --rm tests alembic current
docker compose -p orders-stock-test -f compose.test.yml run --rm tests alembic check
```

## Etapa 5 — Verificación del 16 de diciembre de 2026

Rama `orders`. Contrato y criterios en [spec.md](spec.md). Todas las ejecuciones usaron el servicio tests y PostgreSQL aislado.

| Tarea | RED observado | GREEN observado |
|---|---|---|
| T-05.01 · AC-08 · RN-07 | 3 fallos de creación y permisos. POST devolvía 404. | 3 aprobadas. UUID v4, propietario autenticado, UTC, PENDING, lista vacía, total 0.00 y persistencia. Campos controlados por el servidor rechazados con 422. |
| T-05.02 · AC-10 · RN-07 | 4 fallos. Listado 405 y detalle 404. | 7 acumuladas. Dos clientes aislados y ADMIN con lectura global. Se comprobó 403 para acceso ajeno, 401 sin token, 404 para UUID inexistente y 422 para formato inválido. |
| T-05.03 · AC-09 · RN-01 y RN-07 | 13 fallos y 1 prueba ya verde. El dominio admitía cantidades inválidas y faltaba la ruta. El caso de recursos inexistentes ya obtenía 404. | 21 acumuladas. Solo el dueño puede agregar. La repetición conserva UUID y precio original. El estado CONFIRMED se preparó por SQL en pruebas para verificar 409. El stock permaneció intacto. |
| T-05.04 · AC-13 · RN-06 | 3 fallos. El total permanecía en 0.00. | 24 acumuladas. Se verificó 2 × 10.25 + 3 × 0.10 = 20.80 en dominio, API y base de datos, además de importes grandes. |

REFACTOR — Se centralizó la verificación de existencia y propiedad en `_accessible`. Se agregaron dos pruebas con dobles y dos de integración para límites, precio suministrado y concurrencia. Dos solicitudes simultáneas acumularon 2 + 3 unidades, una línea, total 51.25 y stock intacto. Se corrigió una colisión de nombres entre módulos de prueba. Ese error de colección no se contabilizó como RED.

Regresión con 85 pruebas aprobadas en 8,10 s (57 anteriores y 28 nuevas). Una advertencia conocida de Starlette sobre HTTPX. Alembic 0004 sin diferencias. Se revisaron restricciones, claves foráneas y unicidad por pedido y producto. En otra base temporal vacía se probó el ciclo 0004 → 0003 → 0004. No se ejecutó downgrade en bases con datos de desarrollo.

Para reproducir las verificaciones desde la raíz

```powershell
docker compose -p orders-stock-test -f compose.test.yml run --rm --build tests python -m pytest -q --assert=plain -p no:cacheprovider --tb=short tests/unit/test_order.py tests/application/test_order_permissions.py tests/integration/test_orders.py
docker compose -p orders-stock-test -f compose.test.yml run --rm --build tests
docker compose -p orders-stock-test -f compose.test.yml run --rm tests alembic current
docker compose -p orders-stock-test -f compose.test.yml run --rm tests alembic check
```


## Etapa 6 — Implementación y verificación parcial, 16 de diciembre de 2026

Asistencia mediante ChatGPT sobre la instantánea ZIP de main `8cb0a19034684012dca9716b32183ae8ff4d27d8`. Se conservó la especificación, el plan y las migraciones. Ver [P-008](../docs/PROMPTS.md).

| Tarea | Evidencia observada y pendiente |
|---|---|
| T-06.01 · FR-11 / AC-11 · RN-02, RN-03, RN-05, RN-07 | RED: 14 pruebas nuevas del núcleo fallaron por métodos/excepciones/puertos de confirmación aún inexistentes. GREEN: 36 pruebas unitarias y de aplicación aprobadas (incluidas las 14 nuevas). Cuatro pruebas HTTP nuevas escritas; ejecución pendiente. |
| T-06.02 · FR-12 / AC-12 · RN-03, RN-04 | Implementación: bloqueo de pedido y productos, validación previa, sesión compartida, commit único y rollback explícito. Prueba de fallo inducido después de escribir stock y estado preparada; ejecución en PostgreSQL pendiente. |
| T-06.03 · AC-09, AC-11, AC-12 | Tres pruebas de integración añadidas para mismo pedido, competencia por stock y edición simultánea. Resultados pendientes de ejecución en Docker. |

Comandos ejecutados en el entorno de asistencia (sin Docker ni PostgreSQL):

```text
python -m pytest -q --tb=no tests/unit/test_confirmation_domain.py tests/application/test_confirm_order.py
14 failed (RED, funcionalidad ausente)
python -m pytest -q tests/unit tests/application
36 passed (GREEN)
python -m compileall -q app tests
sin errores de compilación
```

No se afirma que la suite HTTP o PostgreSQL haya pasado. El equipo debe ejecutar el comando completo de Compose y anotar el resultado observado, comprobar migraciones, persistencia y secretos, y marcar las tareas de etapas 6–8 que realmente haya verificado. No se requieren cambios del esquema para la confirmación.

## Auditoría y mejora del catálogo — 16 de diciembre de 2026

- T-06.04: RED observado: `python -m pytest -q tests/application/test_create_product.py` devolvió 1 fallo y 1 éxito. La prueba de conflicto falló porque el caso de uso ignoraba el resultado del repositorio. GREEN observado: `python -m pytest -q tests/unit tests/application` devolvió 37 passed. `python -m compileall -q app alembic tests scripts` terminó sin errores.
- Se añadió 0005 con clave normalizada generada y restricción UNIQUE; respuesta HTTP 409 y pruebas de variantes, concurrencia y longitud. Los nombres de los productos de prueba anteriores ahora son únicos entre casos.
- T-07.02: se añadió una prueba de persistencia de pedido confirmado tras reiniciar la aplicación y un healthcheck de OpenAPI en Compose. `scripts/verify_live.py` comprueba el flujo HTTP real y permite comprobar persistencia tras un reinicio de contenedores.
- Pendiente: ejecutar suite completa con PostgreSQL, alembic current/check, prueba funcional y persistencia según VERIFICACION.md. No se ejecutó Docker ni se verificó GitHub en esta revisión. No se simulan resultados ni commits.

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
