# Guía de desarrollo

## Contexto y límites

Leer [memoria](memory.md), [especificación](specs/spec.md), [plan](specs/plan.md) y [tareas](specs/tasks.md) antes de continuar. El enunciado local `proyecto_final.md` define los mínimos del profesor. Señalar discrepancias al equipo y someter cambios importantes de arquitectura o comportamiento a revisión antes de incorporarlos.

Trabajar en la etapa autorizada. Evitar funcionalidades adicionales, capas sin uso y cambios ajenos a la tarea. No hacer commits ni pushes sin autorización expresa. Conservar el trabajo previo del equipo.

## Convenciones

- Escribir documentación y explicaciones en español. Usar inglés para identificadores, rutas, nombres de archivos de código y pruebas. Seguir PEP 8, `snake_case` para funciones y módulos, `PascalCase` para clases y `UPPER_CASE` para constantes.
- Mantener el monolito modular en `app/modules/`. Crear archivos y puertos cuando haya un caso de uso concreto. Separar entidades Python, esquemas HTTP Pydantic y tablas SQLModel.
- El dominio no importa FastAPI, SQLModel ni infraestructura. La aplicación coordina permisos, puertos y reglas. Los adaptadores traducen HTTP, credenciales y persistencia. Conectar implementaciones desde la composición de la aplicación.
- Obtener identidad y permisos del usuario autenticado. Nunca confiar en un rol, propietario, estado o total enviado por el cliente. Evitar secretos, hashes y tokens en registros, respuestas indebidas, documentación y Git.
- Usar UUID v4, UTC y dinero decimal. En confirmación, compartir una sola sesión y transacción entre pedidos y productos. Ningún repositorio hace commit autónomo. Respetar el orden de bloqueo del [plan](specs/plan.md).

## Flujo por tarea

1. Localizar la necesidad, FR, RN aplicables y AC. Actualizar primero la especificación ante cambios de comportamiento aprobados. Alinear plan y tareas.
2. Escribir la prueba y ejecutarla. Registrar el fallo esperado (RED). Un problema del entorno no demuestra la regla.
3. Implementar lo mínimo y ejecutar de nuevo (GREEN). Refactorizar si aporta claridad y repetir las pruebas afectadas.
4. Probar reglas puras en `tests/unit/`, casos de uso con dobles en `tests/application/` y HTTP y persistencia en `tests/integration/`. Verificar bloqueos con sesiones independientes de PostgreSQL real en una base de pruebas aislada.
5. Registrar en tareas el comando, resultado observado y evidencia disponible. Actualizar [memoria](memory.md) y [prompts](docs/PROMPTS.md) relevantes sin inventar verificaciones ni atribuir modos no usados.
6. Con autorización, agrupar commits pequeños por hito identificable con prefijos como `docs:`, `test:`, `feat:` o `refactor:`. Mantener la autoría real del equipo y revisar el contenido antes de publicar.
