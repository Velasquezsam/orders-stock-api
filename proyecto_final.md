Universidad Católica Andrés Bello Escuela de Ingeniería Informática

Desarrollo de APIs con Python

## Proyecto Final

## API de Gestión de Pedidos y Stock

## 1. Descripción general

El proyecto final consiste en diseñar e implementar el backend de un sistema de gestión de productos, pedidos y disponibilidad de stock, aplicando los conceptos, herramientas y principios desarrollados durante el semestre. La solución deberá construirse como una API REST utilizando FastAPI, con persistencia en PostgreSQL, autenticación mediante OAuth2 y JWT, desarrollo guiado por Specification-Driven Development (SDD), aplicación de Test-Driven Development (TDD), una organización basada en los principios de Arquitectura Hexagonal tratados en la asignatura, usando Docker y Docker Compose como estrategia de contenedores y Git y GitHub para el manejo de versiones. Durante el desarrollo podrá utilizarse OpenCode como agente de asistencia, siguiendo un proceso controlado de especificación, planificación, implementación, verificación y refactorización.

No se requiere desarrollar frontend, aplicación móvil ni interfaz gráfica.

## 2. Modalidad de trabajo

El proyecto deberá realizarse obligatoriamente en equipos de:

- 2 estudiantes, o

- 3 estudiantes.

No se aceptarán proyectos individuales. Todos los integrantes deberán conocer y comprender la totalidad de la solución entregada,

independientemente de cómo hayan distribuido internamente las tareas.

## 3. Valor de la actividad

El proyecto final representa el 15 % de la calificación total de la asignatura.


La calificación correspondiente al proyecto se distribuirá de la siguiente manera:

- 60 %: entrega del proyecto. 40 %: defensa oral individual.

La calificación de la entrega será común al equipo y corresponderá a la solución presentada, su documentación y los artefactos asociados al proceso de desarrollo. La defensa será evaluada individualmente y permitirá comprobar la comprensión que cada integrante posee sobre la solución desarrollada, las decisiones tomadas y los conceptos aplicados.

La defensa es obligatoria para todos los integrantes del equipo.

## 4. Escenario

Una empresa comercial necesita disponer de un servicio backend que permita administrar su catálogo de productos, controlar la existencia disponible y registrar los pedidos realizados por sus clientes.

El sistema deberá contemplar dos perfiles de usuario:

- ADMIN

- CUSTOMER

Los usuarios deberán autenticarse mediante OAuth2 y utilizar un token JWT para acceder a las operaciones protegidas. Los administradores serán responsables de la gestión de productos y podrán consultar los pedidos registrados en el sistema. Los clientes podrán consultar productos, crear pedidos, agregar productos a sus pedidos, consultar sus propios pedidos y confirmarlos. El sistema deberá impedir operaciones no autorizadas y mantener toda la información relevante de

forma persistente.

## 5. Usuarios y perfiles

Los usuarios deberán almacenarse de forma persistente en PostgreSQL. Cada usuario deberá contener, como mínimo:

identificador; correo electrónico o nombre de usuario; contraseña almacenada de forma segura; perfil.

Los perfiles disponibles serán exclusivamente:


ADMIN

CUSTOMER

- 5.1. Registro de clientes

El sistema deberá permitir el registro de nuevos usuarios con perfil CUSTOMER. El mecanismo de registro público no deberá permitir seleccionar o asignar el perfil ADMIN. Una operación posible sería:

POST /auth/register

## 5.2. Administrador inicial

El sistema deberá disponer de al menos un usuario ADMIN inicial. Las credenciales necesarias para crear este usuario deberán suministrarse mediante variables de entorno. Al iniciar la aplicación deberá verificarse si existe el usuario administrador inicial. Si no existe, deberá ser creado utilizando los datos de configuración disponibles. La contraseña deberá almacenarse de forma segura y nunca en texto plano. Si el administrador ya existe, el proceso de inicialización no deberá crear usuarios duplicados. No se requiere implementar un módulo completo de administración de usuarios, recuperación de

contraseñas o modificación de perfiles.

## 6. Perfiles y permisos

## 6.1. Perfil ADMIN

Como mínimo, un usuario con perfil ADMIN deberá poder:

- autenticarse;

- crear productos;

- consultar productos;

- consultar un producto por identificador;

- consultar disponibilidad de stock;

- consultar los pedidos registrados en el sistema.

## 6.2. Perfil CUSTOMER

Como mínimo, un usuario con perfil CUSTOMER deberá poder:

- registrarse;


- autenticarse; consultar productos; crear pedidos; agregar productos a sus propios pedidos; consultar sus propios pedidos; consultar un pedido propio por identificador; confirmar sus pedidos.

Un usuario CUSTOMER no deberá poder:

- crear productos; modificar directamente el inventario; consultar pedidos pertenecientes a otros clientes;

- asignarse a sí mismo el perfil ADMIN.

## 7. Identificadores

Las principales entidades persistentes del sistema deberán utilizar UUID como clave primaria. Como mínimo, deberán utilizar UUID:

- usuarios; productos; pedidos; elementos de pedido.

No deberán utilizarse identificadores numéricos autoincrementales para estas entidades. Las relaciones entre las entidades deberán utilizar los UUID correspondientes como claves foráneas cuando sea necesario.

## 8. Productos

El sistema deberá permitir administrar productos con la siguiente información mínima:

- identificador UUID; nombre; descripción opcional;

- precio;


cantidad disponible.

Como mínimo deberán existir operaciones equivalentes a:

POST /products GET /products GET /products/{id}

La creación de productos deberá estar restringida al perfil ADMIN.

La consulta de productos podrá estar disponible para usuarios autenticados.

## 9. Pedidos

Un pedido deberá estar asociado a un usuario con perfil CUSTOMER y podrá contener uno o varios productos.

Como mínimo deberá contener:

identificador UUID; cliente; fecha de creación; estado; productos; cantidades; total.

El sistema deberá permitir operaciones equivalentes a:

POST /orders GET /orders/{id} POST /orders/{id}/items POST /orders/{id}/confirm

Podrán utilizarse otras rutas siempre que representen correctamente las funcionalidades requeridas y

estén justificadas por el diseño adoptado.

## 10. Reglas de negocio mínimas

La solución deberá implementar, como mínimo, las siguientes reglas.

RN-01 — Cantidad válida

No se podrá agregar a un pedido una cantidad igual o menor que cero de un producto.


## RN-02 — Pedido con productos

Un pedido deberá contener al menos un producto antes de poder ser confirmado.

## RN-03 — Disponibilidad de stock

Un pedido no podrá confirmarse si alguno de sus productos no posee stock suficiente.

## RN-04 — Actualización del inventario

Cuando un pedido sea confirmado correctamente, deberá descontarse del inventario la cantidad

correspondiente de cada producto.

## RN-05 — Confirmación única

Un pedido confirmado no podrá volver a confirmarse.

## RN-06 — Cálculo del total

El total del pedido deberá calcularse a partir del precio de los productos y las cantidades solicitadas.

## RN-07 — Propiedad del pedido

Un cliente solo podrá consultar y modificar pedidos propios.

## RN-08 — Autorización administrativa

Las operaciones de administración de productos deberán restringirse al perfil ADMIN. La lógica correspondiente a estas reglas deberá localizarse en componentes apropiados de la solución y

evitar dependencias innecesarias con FastAPI o PostgreSQL.

## 11. Autenticación y autorización

La aplicación deberá implementar autenticación utilizando:

- OAuth2

- JWT

La solución deberá permitir obtener un token de acceso a partir de credenciales válidas. Como mínimo deberá existir una operación equivalente a:

POST /auth/token

El token deberá permitir identificar al usuario autenticado y determinar su perfil.

Las operaciones protegidas deberán validar:

- existencia del token;

- validez del token;


- identidad del usuario; permisos asociados al perfil.

La solución deberá diferenciar claramente entre:

- autenticación: determinar quién es el usuario; autorización: determinar qué operaciones puede realizar.

Las contraseñas no deberán almacenarse en texto plano.

## 12. Persistencia

La aplicación deberá utilizar PostgreSQL como sistema de base de datos. Como mínimo deberán persistirse:

- usuarios; productos; pedidos; elementos de pedido; estados necesarios para conservar el comportamiento de la aplicación.

Las relaciones deberán modelarse utilizando claves primarias y foráneas según corresponda.

Los datos deberán mantenerse después de detener y volver a iniciar la aplicación.

## 13. FastAPI

FastAPI deberá utilizarse como adaptador de entrada HTTP.

La solución deberá contemplar correctamente:

- definición de rutas; validación de solicitudes; modelos de entrada y salida; códigos de estado HTTP; tratamiento de errores; autenticación; autorización; inyección de dependencias cuando corresponda.

Las reglas de negocio no deberán quedar acopladas innecesariamente a FastAPI.


## 14. Arquitectura Hexagonal

La solución deberá aplicar los principios de Arquitectura Hexagonal estudiados durante el curso.

Deberá poder distinguirse claramente entre:

- dominio; casos de uso o aplicación; puertos; adaptadores de entrada; adaptadores de salida; persistencia; configuración e infraestructura.

FastAPI y PostgreSQL deberán tratarse como tecnologías externas al núcleo de negocio. La estructura exacta de carpetas, módulos, clases e interfaces será decisión del equipo, siempre que pueda explicarse y justificarse.

No se exige una estructura específica de nombres.

## 15. Specification-Driven Development

El desarrollo deberá seguir un proceso basado en especificaciones. Para las funcionalidades relevantes deberán mantenerse artefactos que permitan identificar el flujo:

- Necesidad → Especificación → Plan → Tareas → Pruebas → Implementación → Verificación

Como mínimo deberán existir artefactos equivalentes a:

spec.md plan.md tasks.md

Los documentos deberán mantener trazabilidad entre:


- necesidad;

- requisitos;

- criterios de aceptación;

- decisiones;

- tareas;

- pruebas;

- resultado obtenido.

No se espera documentación innecesariamente extensa.

Los artefactos deberán ser útiles para dirigir, controlar y recuperar el contexto del desarrollo.

## 16. Test-Driven Development

Las funcionalidades principales deberán desarrollarse aplicando TDD. El proceso deberá evidenciar el ciclo:

Prueba

- RED

- Implementación mínima

- GREEN

- Refactor, cuando corresponda

Las pruebas deberán cubrir particularmente las reglas de negocio.

Entre otros casos relevantes, deberán considerarse situaciones relacionadas con:

- registro válido de un cliente;

- autenticación válida e inválida;

- acceso permitido según perfil;

- acceso rechazado por falta de permisos;

- creación válida de productos;

- cantidades inválidas;

- creación de pedidos;

- intento de confirmar un pedido vacío;

- intento de confirmar un pedido sin stock suficiente;

- confirmación correcta;


- reducción correcta del inventario; intento de confirmar nuevamente un pedido; cálculo correcto del total; intento de consultar pedidos de otro cliente.

Los equipos podrán incorporar pruebas adicionales según el diseño adoptado.

## 17. Uso de OpenCode

OpenCode podrá utilizarse como agente de asistencia durante el desarrollo. El equipo deberá dirigir explícitamente el trabajo realizado por el agente. No se considera suficiente solicitar al agente que genere el proyecto completo mediante una única instrucción.

Deberá poder observarse un proceso que incluya actividades como:

- análisis de necesidades; generación y revisión de especificaciones; planificación; generación de tareas; diseño de pruebas; implementación; revisión; corrección; refactorización.

Las propuestas del agente que afecten significativamente el diseño, arquitectura o comportamiento deberán ser revisadas antes de su incorporación.

## 18. Registro de prompts

El repositorio deberá incluir un documento que registre los prompts relevantes utilizados para dirigir al agente. Puede utilizarse, por ejemplo:

docs/PROMPTS.md

No es necesario registrar interacciones triviales.

Deberán incluirse principalmente prompts relacionados con:


análisis de necesidades; especificaciones; planes; tareas; diseño de pruebas; implementación; decisiones arquitectónicas; refactorizaciones; corrección de problemas relevantes.

Cuando corresponda, deberá indicarse también el modo utilizado en OpenCode, por ejemplo:

PLAN BUILD

El registro deberá permitir comprender cómo fue dirigido el agente durante la evolución del proyecto.

## 19. Memoria del proyecto

El repositorio deberá incluir un archivo de seguimiento, por ejemplo:

memory.md

Su finalidad será permitir recuperar rápidamente el estado del proyecto ante:

- cambio de sesión; pérdida de contexto; cambio de agente; continuación del trabajo por otro integrante.

Podrá contener:

estado actual; decisiones tomadas; funcionalidades completadas;

trabajo pendiente; restricciones vigentes; última verificación realizada; próximo paso.


No deberá convertirse en una transcripción completa de las conversaciones con el agente.

## 20. Control de versiones y GitHub

El proyecto deberá utilizar Git durante todo el proceso de desarrollo. La entrega se realizará mediante la URL del repositorio GitHub del proyecto. El repositorio deberá utilizarse durante el desarrollo y no únicamente como mecanismo para publicar el resultado final. El historial deberá permitir observar una evolución razonable del proyecto y la participación de los diferentes integrantes. No se establece una cantidad mínima de commits. Se espera que los commits correspondan a cambios o hitos identificables. Ejemplos:

chore: initialize project docs: define product specification test: define product creation behavior feat: implement product creation docs: define order confirmation specification test: define order confirmation behavior feat: implement order confirmation refactor: introduce persistence adapter

## 21. Entrega

La entrega consistirá en la URL del repositorio GitHub correspondiente al proyecto.

## Fecha límite

La URL deberá ser entregada a más tardar el: miércoles 16 de diciembre de 2026 a las 11:59 p. m. El equipo que no haya realizado la entrega de la URL dentro del plazo establecido no tendrá derecho a presentar la defensa del proyecto. No se aceptará como sustitución de la entrega un archivo comprimido, copia local del proyecto u otro mecanismo diferente al establecido. Antes de realizar la entrega, el equipo deberá verificar:

- construcción correcta de la aplicación;


- funcionamiento de PostgreSQL; ejecución correcta de las pruebas; funcionamiento de OAuth2 y JWT; funcionamiento de los perfiles ADMIN y CUSTOMER; ausencia de secretos versionados; consistencia de la documentación; funcionamiento de las operaciones principales;

- acceso correcto al repositorio por parte del docente.

## 22. Contenerización

La solución deberá poder ejecutarse utilizando Docker Compose.

Como mínimo deberán existir los servicios necesarios para:

- API; PostgreSQL.

Podrán utilizarse servicios auxiliares cuando el equipo los considere necesarios y pueda justificar su incorporación.

El procedimiento de ejecución deberá estar documentado en el README.md.

## 23. Documentación del repositorio

El repositorio deberá contener, como mínimo, elementos equivalentes a:

README.md AGENTS.md memory.md Dockerfile docker-compose.yml requirements.txt .env.example

app/ tests/ specs/


docs/

La organización interna podrá variar según la arquitectura adoptada. El README.md deberá indicar como mínimo:

- propósito del proyecto; integrantes; requisitos; procedimiento de ejecución; procedimiento para ejecutar las pruebas; variables de entorno requeridas; arquitectura adoptada; principales decisiones de diseño; forma de autenticarse; forma de utilizar los perfiles disponibles; procedimiento necesario para disponer del usuario ADMIN inicial.

No deberán incluirse en GitHub:

- claves privadas; tokens; contraseñas reales; archivos .env con credenciales.

## 24. Demostración del proyecto

Durante la última sesión de la asignatura, cada equipo deberá presentar la solución funcionando en una laptop propia.

El equipo será responsable de disponer previamente de:

- proyecto configurado;

- servicios activos;

- base de datos disponible;

- variables de entorno necesarias;

- usuarios necesarios para la demostración;

- datos de prueba cuando sean requeridos.


El docente no realizará la instalación ni configuración del proyecto durante la defensa. Durante la demostración deberán poder mostrarse, como mínimo:

registro de un usuario CUSTOMER; autenticación; comportamiento de los perfiles ADMIN y CUSTOMER; gestión de productos; creación de pedidos; incorporación de productos a un pedido; confirmación de pedidos; modificación del stock; persistencia de la información;

ejecución de pruebas automatizadas.

## 25. Defensa individual

Después de la demostración, cada integrante deberá realizar una defensa oral individual.

La defensa podrá incluir preguntas relacionadas con cualquier parte del proyecto.

## 26. Responsabilidad individual

Aunque el proyecto se desarrolle en equipo, cada integrante deberá comprender la solución completa. La distribución interna de tareas no limita los contenidos que podrán ser considerados durante la defensa. Por tanto, expresiones como:

“Esa parte la realizó otro integrante.”

no eximen al estudiante de conocer su propósito, funcionamiento o relación con el resto del sistema.

La calificación obtenida en la defensa será individual.

## 27. Alcance

El proyecto corresponde exclusivamente al backend. No se requiere:

- frontend;


- aplicación móvil;

- interfaz gráfica;

- despliegue en servicios cloud;

- integración con sistemas de pago;

- facturación;

- sistemas externos de envío;

- recuperación de contraseña;

- verificación de correo electrónico;

- administración completa de usuarios.

Estos elementos podrán incorporarse voluntariamente, pero no sustituyen los requisitos obligatorios. Se recomienda priorizar:

correctitud + organización + trazabilidad + pruebas + claridad + coherencia arquitectónica

antes que aumentar innecesariamente la cantidad de funcionalidades.
