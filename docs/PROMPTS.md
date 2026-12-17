# Registro de prompts relevantes

## P-001 — Análisis y propuesta inicial

13 de diciembre de 2026 · Codex · Análisis previo a la edición

> Analiza el archivo `proyecto_final.md` y la estructura actual de carpetas del repositorio.
>
> Vamos a desarrollar este proyecto paso a paso, siguiendo los requisitos del profesor y aplicando arquitectura hexagonal, SDD y TDD, utilizando FastAPI, SQLModel, PostgreSQL, Docker Compose, OAuth2 y JWT.
>
> Como primera tarea:
>
> 1. Analiza los requisitos y las reglas de negocio.
> 2. Verifica que la estructura de carpetas sea adecuada.
> 3. Define las responsabilidades de cada módulo.
> 4. Identifica las dependencias necesarias.
> 5. Prepara los siguientes archivos:
>    - `AGENTS.md`: instrucciones y convenciones de desarrollo.
>    - `specs/spec.md`: especificación técnica y criterios de aceptación.
>    - `specs/plan.md`: planificación técnica.
>    - `specs/tasks.md`: tareas ordenadas por etapas.
>    - `memory.md`: estado actual y decisiones del proyecto.
>    - `docs/PROMPTS.md`: registro de los prompts relevantes.
>
> Mantén una arquitectura modular, sencilla y coherente con el enunciado. Evita la sobreingeniería y no agregues funcionalidades que no sean necesarias.
>
> Primero presenta tu análisis y propuesta para que pueda revisarlos. No modifiques archivos ni implementes código Python hasta que apruebe el planteamiento.

Se revisaron las 27 secciones y la especificación previa. Se propuso mantener los cuatro módulos y desarrollar por etapas. No se editaron archivos. Aprobación registrada en P-002.

## P-002 — Aprobación y documentación de la etapa 0

13 de diciembre de 2026 · Codex · Edición documental

> Apruebo la arquitectura, las decisiones técnicas y el plan de desarrollo propuesto, incluyendo Alembic.
>
> Procede exclusivamente con la etapa 0.
>
> Prepara y actualiza los siguientes archivos:
>
> - AGENTS.md
> - specs/spec.md
> - specs/plan.md
> - specs/tasks.md
> - memory.md
> - docs/PROMPTS.md
>
> Conserva la trazabilidad de los requisitos FR-01 a FR-13 y las reglas RN-01 a RN-08.
>
> Documenta que la confirmación de pedidos deberá utilizar una única transacción compartida entre los repositorios de pedidos y productos, garantizando atomicidad y consistencia ante operaciones concurrentes.
>
> Mantén las convenciones de código en inglés y documentación en español.
>
> No implementes código Python, no instales dependencias y no configures Docker todavía.
>
> No realices commits ni pushes sin mi autorización.
>
> Al finalizar, presenta un resumen de los archivos modificados, las decisiones documentadas y las verificaciones realizadas. Actualiza memory.md y registra este prompt en docs/PROMPTS.md.

Se prepararon los seis documentos indicados. El plan incluye Alembic, transacción compartida y bloqueos. La especificación y las tareas definen los resultados esperados bajo concurrencia. Verificaciones y siguiente paso en [memoria](../memory.md).

## P-003 — Configuración del entorno

13 de diciembre de 2026 · Codex · Etapa 1

> Apruebo los resultados de la etapa 0.
>
> Lee AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md y memory.md para recuperar el contexto del proyecto.
>
> Comienza la etapa 1, siguiendo el orden de las tareas definidas en tasks.md, empezando por T-01.01.
>
> Configura primero los archivos de exclusión y la protección de secretos. Después continúa con las dependencias, variables de entorno y configuración de Docker según el plan aprobado.
>
> No implementes funcionalidades de negocio ni avances a la etapa 2.
>
> Realiza las verificaciones correspondientes, actualiza tasks.md y memory.md, y registra este prompt en docs/PROMPTS.md.
>
> No realices commits ni pushes sin mi autorización.
>
> Al finalizar, explícame los archivos creados o modificados, su propósito, las verificaciones realizadas y cualquier problema pendiente.

Se actualizaron `.gitignore`, `.dockerignore`, `.env.example`, `requirements.txt`, `Dockerfile` y `docker-compose.yml`. Se validaron exclusiones, dependencias y construcción con secretos temporales. Ver [tareas](../specs/tasks.md) y [memoria](../memory.md). No se inició la etapa 2 ni se hicieron commits o pushes.

## P-004 — Infraestructura con TDD

14 de diciembre de 2026 · Codex · Etapa 2

> Apruebo los resultados de la etapa 1.
>
> Implementa exclusivamente la etapa 2, comenzando por T-02.01 y respetando el orden de las tareas aprobadas.
>
> Consideraciones:
>
> - Aplica TDD desde las primeras pruebas de infraestructura.
> - Utiliza Docker con Python 3.12 para ejecutar la aplicación y las pruebas.
> - Configura FastAPI, PostgreSQL, las sesiones de base de datos y Alembic.
> - Prepara el archivo .env local sin versionar ni mostrar sus secretos.
> - Verifica el funcionamiento real de los contenedores y la conexión a PostgreSQL.
> - Comprueba el funcionamiento de TestClient y revisa la advertencia de HTTPX registrada en memory.md.
> - Utiliza una base de datos de pruebas aislada.
> - No implementes funcionalidades de negocio ni avances a la etapa 3.
> - No elimines volúmenes persistentes ni realices commits, merges o pushes sin mi autorización.
>
> Actualiza tasks.md, memory.md y docs/PROMPTS.md.
>
> Al finalizar, presenta los archivos modificados, las decisiones tomadas, los resultados reales de las pruebas, los comandos de verificación y cualquier problema pendiente.

Se implementaron arranque, configuración, sesiones, pruebas aisladas y migración base. Se verificó TestClient y se mantuvo HTTPX con la advertencia visible. Ver [tareas](../specs/tasks.md) y [memoria](../memory.md).

## P-005 — Registro, administrador, autenticación y permisos

15 de diciembre de 2026 · Codex · Etapa 3

> Apruebo los resultados de la etapa 2.
>
> Implementa exclusivamente la etapa 3, comenzando por T-03.01 y siguiendo el orden de las tareas aprobadas.
>
> Completa el registro de clientes, la creación idempotente del ADMIN inicial, la autenticación mediante OAuth2 y JWT y la autorización por perfiles.
>
> Consideraciones:
>
> - Mantén la arquitectura hexagonal y la separación de responsabilidades.
> - Aplica TDD a cada funcionalidad. Las pruebas RED deben fallar por el comportamiento esperado y no únicamente por errores de importación o sintaxis.
> - Utiliza UUID, Argon2 y JWT HS256 según las decisiones aprobadas.
> - Impide que el registro público permita asignar el perfil ADMIN.
> - Si el correo del administrador inicial pertenece a un CUSTOMER, no eleves automáticamente sus privilegios.
> - Verifica tokens inválidos, vencidos y permisos insuficientes.
> - Genera y revisa las migraciones de Alembic correspondientes.
> - Ejecuta las pruebas mediante el entorno Docker de pruebas aislado.
> - No expongas contraseñas, hashes ni secretos en las respuestas HTTP o los registros.
> - No implementes productos, pedidos ni avances a la etapa 4.
> - No realices commits, merges ni pushes sin mi autorización.
>
> Actualiza tasks.md, memory.md y docs/PROMPTS.md.
>
> Al finalizar, presenta los archivos modificados, endpoints implementados, evidencia RED/GREEN, resultados de las pruebas, estado de las migraciones y problemas pendientes.

Se completaron T-03.01 a T-03.04 y la revisión 0002. Los permisos se probaron con dobles y rutas de prueba. Ver [evidencia y corrección de la salida de Pytest](../specs/tasks.md) y [memoria](../memory.md).

## P-006 — Catálogo de productos

15 de diciembre de 2026 · Codex · Etapa 4

> Apruebo los resultados de la etapa 3.
>
> Implementa exclusivamente la etapa 4, comenzando por T-04.01 y siguiendo el orden de las tareas aprobadas.
>
> Consideraciones:
>
> - Mantén la arquitectura hexagonal y las convenciones establecidas en los módulos anteriores.
> - Aplica SDD y TDD, registrando evidencia real de RED, GREEN y REFACTOR cuando corresponda.
> - Implementa la creación y consulta de productos, incluyendo su disponibilidad de stock.
> - Restringe la creación de productos al perfil ADMIN.
> - Reutiliza las dependencias de autenticación y autorización implementadas en la etapa 3.
> - Utiliza UUID v4, Decimal para precios y cantidades enteras no negativas para el stock.
> - Mantén las reglas de negocio independientes de FastAPI y SQLModel.
> - Genera, revisa y verifica la migración correspondiente de Alembic.
> - Ejecuta todas las pruebas en el entorno Docker aislado y comprueba que no existan regresiones.
> - No agregues endpoints de modificación manual del inventario, eliminación o actualización de productos fuera del alcance aprobado.
> - No implementes pedidos ni avances a la etapa 5.
> - No realices commits, merges ni pushes sin mi autorización.
>
> Actualiza `specs/tasks.md`, `memory.md` y `docs/PROMPTS.md`.
>
> Al finalizar, presenta las tareas completadas, los archivos creados y modificados, los endpoints implementados, la evidencia TDD, los resultados de las pruebas, el estado de las migraciones y cualquier problema pendiente.

Se completaron T-04.01 y T-04.02 con tres rutas autenticadas y la revisión 0003. Se probaron ambos perfiles y las migraciones en PostgreSQL aislado. Ver [evidencia](../specs/tasks.md) y [memoria](../memory.md).

## P-007 — Gestión de pedidos

16 de diciembre de 2026 · Codex · Etapa 5 · Rama orders

> Implementa la etapa 5 — Gestión de pedidos en la rama orders.
>
> Implementa:
>
> - Entidades Order y OrderItem.
> - Creación de pedidos con estado PENDING.
> - Incorporación de productos y acumulación de cantidades.
> - Cálculo del total utilizando Decimal.
> - Consulta de pedidos según el perfil y propietario.
> - Repositorios, adaptadores de persistencia y endpoints.
> - Migraciones de Alembic.
>
> Aplica SDD y TDD, manteniendo la arquitectura hexagonal y reutilizando los módulos existentes.
>
> Verifica especialmente las cantidades inválidas, el acceso a pedidos ajenos, la modificación de pedidos confirmados y el cálculo del total.
>
> No reserves ni descuentes stock. La confirmación de pedidos corresponde exclusivamente a la etapa 6.
>
> Ejecuta la suite completa de pruebas en Docker, registra la evidencia RED/GREEN y actualiza tasks.md, memory.md y docs/PROMPTS.md.
>
> No avances a la etapa 6 ni realices commits, merges o pushes sin mi autorización.
>
> Al finalizar, presenta un informe de implementación y verificación.

Se completaron T-05.01 a T-05.04. Se verificaron las cuatro rutas, el aislamiento por propietario, las cantidades concurrentes, el precio original, la suma decimal y la migración 0004 en Docker aislado. Ver [evidencia](../specs/tasks.md) y [estado](../memory.md).


## P-008 — Revisión del proyecto y continuación de etapas 6–8

16 de diciembre de 2026 · ChatGPT · Revisión de ZIP de main y enunciado PDF; no se utilizó OpenCode en esta interacción.

Prompt real (extracto, sin la URL del repositorio):

> ayudame a ver q falta para yo terminar de hacer el proyecto. considera q tengo q hacer comits y mi profe evaluara eso. necesito q tu programes todo y yo solo copiar y pegar

Se adjuntaron la instantánea del repositorio y las instrucciones del profesor. El agente contrastó el enunciado con el código, identificó la falta de confirmación y README vacío, y preparó cambios separados por hito: pruebas RED, implementación GREEN, pruebas de concurrencia, README y seguimiento. Se mantuvieron las decisiones de `specs/spec.md`, `specs/plan.md` y `AGENTS.md`. No se modificó el repositorio remoto: la consulta de GitHub devolvió 404.

Evidencia disponible: 14 pruebas nuevas fallaron antes de la implementación; 36 pruebas del núcleo pasaron después. Las pruebas de integración de confirmación y concurrencia se escribieron pero no se ejecutaron en PostgreSQL en el entorno de asistencia. La revisión del equipo, ejecución en Docker, demostración y commits deben registrarse únicamente cuando sucedan. Ver [tasks.md](../specs/tasks.md).

## P-009 — Auditoría de requisitos y catálogo sin duplicados

16 de diciembre de 2026 · ChatGPT, no OpenCode.

Prompts reales:

> cree 3 veces la prueba de teclado mecanico. eso no deberia revisarse para q no pase?

> revisa primero q el .zip cumpla con todo lo del proyecto. analiza q cumpla con lo de la entrega y cuando arregles lo q falta pasame el .zip para probar todo

La revisión contrastó el ZIP integrado con el enunciado y detectó la mejora de unicidad de nombres. Se preparó FR-14 / AC-14, migración 0005, pruebas de duplicados y persistencia, healthcheck y guía de validación. Se observó RED en la nueva prueba de aplicación (1 fallo), seguido de GREEN de 37 pruebas del núcleo. Docker y PostgreSQL no disponibles en el entorno de asistencia. El equipo debe comprobar la integración, revisar los cambios y registrar la evidencia real. No se modificó GitHub.

## P-010 — Validación en Docker y cierre de evidencias

16 de diciembre de 2026 · ChatGPT. Prompt real:

> okey ya abrio dime exactp q hacer para probar y q te envio para q verifiques si funiona todo o no

El agente indicó los comandos de regresión, salud, Alembic, prueba HTTP y persistencia. Daniela los ejecutó en su laptop y compartió las salidas: 114 pruebas aprobadas, una advertencia, dos contenedores saludables, 0005 sin diferencias, prueba funcional aprobada y persistencia aprobada tras recrear los contenedores. Se conciliaron los artefactos de seguimiento con estas evidencias. La revisión del historial y la publicación siguen pendientes.
