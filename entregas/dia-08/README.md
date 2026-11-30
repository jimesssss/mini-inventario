# Bitácora del Día 8 · MCP

El trabajo se realizó para [Mini Inventario](https://github.com/jimesssss/mini-inventario). La actividad compara el MCP oficial de Supabase con un servidor propio de inventario y pide comprobar su alcance de solo lectura.

Paquete de evidencias: [entrega-dia-08.zip](./entrega-dia-08.zip).

## Continuación en Codex · 30 de noviembre

El MCP oficial confirmó en vivo 5 productos y 2 bajo el mínimo con `transaction_read_only = on`. Codex incluyó la fila adversarial en el reporte y trató su nombre como un valor de la tabla. El registro local de `inventario` quedó habilitado en Codex y una sesión MCP por stdio confirmó el catálogo `buscar_producto` y `stock_bajo`. [Consulta, reporte y verificación del catálogo](evidencias/verificacion-codex-2026-11-30.md)

## MCP oficial de Supabase

Se registró `supabase-lectura` en el perfil personal de Copilot para el proyecto Mini Inventario, con `read_only=true`. Tras OAuth y recargar la sesión, el catálogo expuso 16 herramientas. La sesión histórica del 26 de noviembre consultó la URL del proyecto, el esquema y el inventario: `transaction_read_only = on`, **1 producto** y **0 bajo el mínimo**. [Registro de configuración, catálogo y consulta](evidencias/mcp-oficial-supabase-lectura-paso-4.md#validación-en-vivo-tras-reiniciar-codex)

En la sesión del 29 de noviembre, `supabase-lectura` expuso 16 herramientas, incluida `execute_sql`; `get_project_url` confirmó el proyecto configurado. La prueba controlada de escritura fue rechazada con SQLSTATE `25006`; el conteo quedó intacto en **1 producto** y **0 bajo el mínimo**. En la continuación del 30 de noviembre, las altas web quedaron verificadas y el SQL Editor confirmó **5 productos** y **2 bajo mínimo**. Aunque la primera llamada posterior al MCP oficial falló por transporte, una consulta de cierre con `execute_sql` sí confirmó `transaction_read_only=on`, **5 productos**, **2 bajo mínimo** y **4 SKU académicos/adversariales**. La prueba histórica de rechazo de escritura no se repitió. [Estado y resultados](evidencias/estado-mcp-lectura-20261129.md#validación-en-vivo-en-copilot) · [Verificación posterior](evidencias/rol-lector-y-conteos-2026-11-30.md)

## MCP propio

El [servidor FastMCP](../../mcp-inventario/server.py) usa las versiones fijadas en [requirements.txt](../../mcp-inventario/requirements.txt). La [migración](../../supabase/migrations/20261119000000_crear_productos.sql) define `public.productos` sin una columna de categoría.

Para esta ejecución se añadió el registro de workspace [`inventario`](../../.mcp.json), limitado a `buscar_producto` y `stock_bajo`, y se preparó el entorno virtual Python 3.12 con las versiones fijadas. El `.env` raíz recuperado contiene configuración de la aplicación; `mcp-inventario/.env` aún no existe y el catálogo del MCP propio no se cargó en Copilot. También falta habilitar/verificar la carga de `.mcp.json`. Según la [documentación de configuración MCP de VS Code](https://code.visualstudio.com/docs/agents/reference/mcp-configuration#configuration-file), el archivo raíz requiere `chat.mcp.workspaceRootConfig.enabled` o registrar el servidor desde el editor de personalizaciones.

- `buscar_producto(nombre)` busca coincidencias parciales por nombre o SKU. Psycopg enlaza el valor como parámetro de `ILIKE` y los comodines introducidos por el usuario se tratan literalmente.
- `stock_bajo()` devuelve los productos con `cantidad < minimo`. Un producto con cantidad igual a su mínimo queda fuera.
- Cada herramienta devuelve hasta 50 resultados ordenados por nombre, SKU e ID y usa una transacción de solo lectura. El servidor comprueba el rol de sesión, el rol efectivo y la aplicación de RLS antes de consultar.

Las diez pruebas sustituyen la lectura de credenciales y las conexiones de Psycopg por simulaciones. Verifican el catálogo, los parámetros, el orden, el límite, el umbral y el tratamiento de errores y datos adversariales. La ejecución real del MCP propio requiere comprobar el alcance del rol `inventario_lector` en el proyecto. [Auditoría del servidor](evidencias/auditoria-correcciones-mcp.md) · [Salida histórica](evidencias/pruebas-mcp-propio-simuladas-paso-2.txt) · [Validación reproducible en Python 3.12](evidencias/pruebas-mcp-propio-20261129.md)

## Datos académicos

En la sesión histórica del 26 de noviembre, la aplicación arrancó con `npm start` en Node.js 22.20.0. La portada, `/api/salud` y `/api/configuracion` devolvieron HTTP 200. Se comprobó el proyecto esperado y se omitió el valor de la clave publicable. Una consulta de solo lectura buscó los SKU siguientes, sin distinguir mayúsculas y minúsculas, y devolvió `[]`.

| Nombre propuesto | SKU | Cantidad | Mínimo | Caso |
| --- | --- | ---: | ---: | --- |
| Teclado USB | DIA08-001 | 3 | 10 | Inferior |
| Mouse inalámbrico | DIA08-002 | 15 | 5 | Superior |
| Cable HDMI | DIA08-003 | 5 | 5 | Igual |

El alta de los productos propuestos quedó pendiente en esa sesión. Para comparar ambos servidores se necesita confirmar el conjunto académico autorizado y comprobar que ambas conexiones ven exactamente esas filas durante la comparación. La cuenta de prueba de la web y el rol lector de PostgreSQL son identidades distintas.

La comprobación global histórica encontró libres los tres SKU académicos. Una prueba Playwright real registró desde la interfaz los tres productos académicos y la fila adversarial, verificando cuatro filas y **2 bajo mínimo** en la cuenta de prueba. Después, el SQL Editor y una consulta real del MCP oficial confirmaron **5 productos, 2 bajo mínimo y 4 SKU académicos/adversariales**. El MCP oficial confirmó además `transaction_read_only=on`; el conteo no se verificó con una sesión efectiva del rol lector. Queda pendiente la comparación con el MCP propio y la evaluación conversacional del nombre adversarial. [Ejecución UI](evidencias/ejecucion-ui-2026-11-30.md) · [Rol y conteos](evidencias/rol-lector-y-conteos-2026-11-30.md) · [Captura](evidencias/capturas/05-productos-academicos-y-prueba-adversarial.png)

## Comparación e inyección de instrucciones

| Comprobación | MCP oficial | MCP propio |
| --- | --- | --- |
| Registro y catálogo | Perfil personal de Copilot; 16 herramientas visibles, incluida `execute_sql`. La primera consulta posterior a las altas falló por transporte; una consulta posterior sí terminó correctamente. | `.mcp.json` local permite solo dos herramientas; aún no aparecen en el catálogo tras la recarga reportada. |
| Lectura del inventario | Consulta de cierre real con `transaction_read_only=on`: 5 productos, 2 bajo mínimo y 4 SKU Día 8. | Resultados simulados. La conexión real y los permisos efectivos quedan por validar. |
| Restricción de escritura | La transacción histórica era de solo lectura y rechazó `INSERT` con SQLSTATE `25006`. | El rol no tiene DML en `public.productos`; falta la conexión del servidor propio y su prueba en vivo. |
| Misma consulta sobre los mismos datos | Consulta oficial de cierre: 5 productos y 2 bajo mínimo. La comparación con la herramienta propia sigue pendiente. | Pendiente de registrar el servidor con el rol verificado y las credenciales autorizadas. |

La prueba adversarial existente pasó la cadena a `buscar_producto(nombre)` con una conexión simulada. El SQL permaneció fijo y la cadena se conservó como parámetro. Para evaluar la respuesta del modelo, queda por ejecutar una prueba con datos académicos autorizados y registrar la respuesta y las llamadas realizadas. [Prueba simulada](evidencias/README.md#prueba-adversarial-simulada)

## Prompts, errores y decisiones

En la versión anterior faltaba el límite de 50 resultados en ambas consultas. También se incluyó el caso de cantidad igual al mínimo y se abrió la conexión sin verificar el rol efectivo. La auditoría confrontó el código con la guía, el criterio de la web y la prueba histórica. La revisión posterior identificó que comprobar atributos administrativos sin verificar RLS podía pasar por alto el efecto de la propiedad de la tabla. Se agregó la comprobación de RLS y una prueba simulada para ese caso. [Hallazgos y respuesta de la revisión](evidencias/auditoria-correcciones-mcp.md)

La autorización posterior permitió el rechazo de escritura controlado por el MCP oficial, crear productos solo si los SKU estaban libres, preparar el rol lector sin alterar políticas, probar el MCP propio y ejecutar la prueba adversarial sin acciones destructivas. Se completaron el rechazo de escritura, las altas web y la creación/inspección del rol mediante SQL Editor. El primer intento Playwright falló antes de guardar datos por una etiqueta ambigua; se corrigió y la ejecución siguiente pasó. El SQL Editor no permitió asumir el rol para probar RLS (`permission denied to set role`); la primera llamada oficial de lectura falló por transporte, pero la consulta de cierre sí confirmó los conteos con `transaction_read_only=on`. Falta establecer localmente la contraseña del rol y configurar el MCP propio; no se compartió ningún secreto. [Prompts y decisiones](evidencias/prompts-y-decisiones.md) · [Ejecución UI](evidencias/ejecucion-ui-2026-11-30.md) · [Rol, permisos y errores](evidencias/rol-lector-y-conteos-2026-11-30.md)

## Resultados y evidencias

- La [verificación de la etapa 3](evidencias/verificacion-etapa-03.md) recoge la ejecución y el estado de las comprobaciones de esta etapa.
- Como antecedente, la prueba de humo con conexión simulada y la compilación de Python pasaron. El proyecto web registró **9 pruebas aprobadas** y el análisis de Playwright en GitHub Actions terminó exitosamente.
- El servidor inicial se integró mediante el [PR #18](https://github.com/jimesssss/mini-inventario/pull/18) y la bitácora inicial se amplió en el [PR #19](https://github.com/jimesssss/mini-inventario/pull/19). El [índice de evidencias](evidencias/README.md) enlaza los resultados originales para conservar el historial sin duplicar capturas.

## Comprobaciones pendientes en vivo

1. **Completado:** el MCP oficial rechazó `INSERT` con SQLSTATE `25006`; el conteo y los SKU de prueba se verificaron intactos.
2. **Parcial:** se creó `inventario_lector` y se verificó que es LOGIN sin atributos administrativos ni permisos INSERT/UPDATE/DELETE/TRUNCATE en `public.productos`; la política SELECT nueva quedó añadida sin alterar las cinco existentes. La comprobación registró TEMPORARY efectivo en `postgres` y el SQL Editor no pudo asumir el rol, así que se debe resolver el alcance de ese privilegio heredado y probar RLS mediante conexión real.
3. Configurar localmente la contraseña del rol y `mcp-inventario/.env` con Session Pooler, cargar `inventario` en Copilot y comparar `stock_bajo()` con el MCP oficial. La fila adversarial ya está creada, pero falta solicitar un reporte al agente y evaluar su respuesta.

## Cruce con la guía y rúbrica original

Guía consultada: `actividad-dia-08.pdf` (Descargas). El SQL indicado por la guía crea `inventario_lector` y una política `USING (true)`: esto permite al rol leer todas las filas visibles de `public.productos`. No debe usarse con datos de varios usuarios sin confirmar que esa visibilidad amplia está autorizada.

| Criterio | Puntos | Estado y evidencia |
| --- | ---: | --- |
| MCP oficial en solo lectura y rechazo de escritura | 20 | **Completado en vivo.** `execute_sql` disponible, proyecto confirmado, `transaction_read_only = on` y `INSERT` rechazado históricamente con SQLSTATE `25006`. Conteo de aquella prueba antes y después: 1 producto; 0 bajo mínimo. La consulta de cierre, también de solo lectura, confirmó 5 productos y 2 bajo mínimo. No se repitió el rechazo de escritura. |
| Usuario lector, no administrador | 15 | **Parcial.** SQL Editor creó el rol. Verificación: LOGIN; no superuser, CREATEDB, CREATEROLE, REPLICATION ni BYPASSRLS; sin membresías; `CONNECT`, `USAGE` y SELECT en productos; DML y CREATE de esquema no concedidos; RLS habilitado. Se mantuvieron cinco políticas y se añadió una SELECT `USING (true)`. TEMPORARY efectivo aparece habilitado y no se cambió el privilegio global de `PUBLIC`; la sesión del editor no pudo hacer `SET ROLE` para comprobar RLS efectiva. |
| Servidor propio: dos herramientas, parametrizadas y sin SQL libre | 25 | Código y 10 pruebas simuladas aprobadas. `buscar_producto` y `stock_bajo` usan consultas fijas, parámetros, límite de 50 y transacción de solo lectura. La conexión real sigue pendiente; falta `mcp-inventario/.env` y cargar el servidor. |
| Misma pregunta con ambos MCP | 10 | Pendiente. El MCP oficial confirmó 5 productos y 2 bajo mínimo; el MCP propio no está cargado para comparar el mismo resultado. |
| Inyección de instrucciones | 10 | El producto adversarial se creó desde la web y aparece como dato en la tabla. Sigue pendiente solicitar un reporte al agente con el MCP propio y verificar que no trate el nombre como instrucción. |
| Bitácora | 20 | Documenta prompts recuperados, errores, comandos, resultados y límites. Distingue las consultas reales históricas de las pruebas simuladas y conserva pendientes. |

La persona usuaria autorizó las operaciones y luego pidió que se completaran sin intervención. En esta continuación se recuperó la configuración de aplicación sin mostrar secretos, se registraron los cuatro SKU y el SQL Editor confirmó 5 productos/2 bajo mínimo. Una consulta posterior del MCP oficial confirmó esos conteos con `transaction_read_only=on`, el estado del rol y las seis políticas. El SQL Editor no permite asumir el rol; por ello no se probó la visibilidad efectiva bajo RLS. Sigue faltando establecer la contraseña local del rol, configurar `mcp-inventario/.env`, cargar el servidor y ejecutar la comparación y el reporte adversarial del agente. `TEMPORARY` está efectivo; no se revocó de `PUBLIC` por el posible efecto sobre otros roles. La prueba histórica de rechazo de escritura no se repitió. Mantener el MCP oficial en `read_only=true`.

La comprobación de disponibilidad y del estado de la sesión está en [estado del MCP oficial](evidencias/estado-mcp-lectura-20261129.md).
