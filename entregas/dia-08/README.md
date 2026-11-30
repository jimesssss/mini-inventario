# Bitácora del Día 8 · MCP

El trabajo se realizó para [Mini Inventario](https://github.com/jimesssss/mini-inventario). La actividad compara el MCP oficial de Supabase con un servidor propio de inventario y pide comprobar su alcance de solo lectura.

Paquete de evidencias: [entrega-dia-08.zip](./entrega-dia-08.zip).

## MCP oficial de Supabase

Se registró `supabase-lectura` en el perfil personal de Copilot para el proyecto Mini Inventario, con `read_only=true`. Tras OAuth y recargar la sesión, el catálogo expuso 16 herramientas. La sesión histórica del 26 de noviembre consultó la URL del proyecto, el esquema y el inventario: `transaction_read_only = on`, **1 producto** y **0 bajo el mínimo**. [Registro de configuración, catálogo y consulta](evidencias/mcp-oficial-supabase-lectura-paso-4.md#validación-en-vivo-tras-reiniciar-codex)

En la sesión del 29 de noviembre, `supabase-lectura` expuso 16 herramientas, incluida `execute_sql`; `get_project_url` confirmó el proyecto configurado. La prueba controlada de escritura fue rechazada con SQLSTATE `25006`; el conteo quedó intacto en **1 producto** y **0 bajo el mínimo**. Los tres SKU académicos estaban libres. En una continuación posterior, `SHOW transaction_read_only;` devolvió `on`; no se repitieron las consultas de datos. El rol `inventario_lector` no existe y el SQL Editor requiere inicio de sesión. [Estado y resultados de la sesión](evidencias/estado-mcp-lectura-20261129.md#validación-en-vivo-en-copilot)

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

La comprobación global histórica encontró libres los tres SKU académicos. En la continuación actual, una prueba Playwright real inició sesión con la cuenta local de prueba y registró desde la interfaz los tres productos académicos y la fila adversarial, verificando cantidades, mínimos y cuatro filas. La captura muestra **2 productos bajo mínimo** en esa cuenta. Esto no sustituye un conteo global de PostgreSQL ni prueba todavía el comportamiento de un agente ante el texto adversarial. [Ejecución y límites](evidencias/ejecucion-ui-2026-11-30.md) · [Captura real](evidencias/capturas/05-productos-academicos-y-prueba-adversarial.png)

## Comparación e inyección de instrucciones

| Comprobación | MCP oficial | MCP propio |
| --- | --- | --- |
| Registro y catálogo | Perfil personal de Copilot; 16 herramientas visibles, incluida `execute_sql`. Una consulta posterior a la creación de productos falló por error de transporte y no devolvió resultados. | `.mcp.json` local permite solo dos herramientas; aún no aparecen en el catálogo tras la recarga reportada. |
| Lectura del inventario | Consulta real histórica de solo lectura; no se pudo contrastar el estado posterior a las altas. | Resultados simulados. La conexión real y los permisos efectivos quedan por validar. |
| Restricción de escritura | Lectura acreditada por el estado de la transacción. Falta evidencia del rechazo de una escritura. | Herramientas fijas de lectura. Falta comprobar el alcance real del rol. |
| Misma consulta sobre los mismos datos | Pendiente: la llamada posterior a las altas terminó con error de transporte. | Pendiente de registrar el servidor con el rol verificado y las credenciales autorizadas. |

La prueba adversarial existente pasó la cadena a `buscar_producto(nombre)` con una conexión simulada. El SQL permaneció fijo y la cadena se conservó como parámetro. Para evaluar la respuesta del modelo, queda por ejecutar una prueba con datos académicos autorizados y registrar la respuesta y las llamadas realizadas. [Prueba simulada](evidencias/README.md#prueba-adversarial-simulada)

## Prompts, errores y decisiones

En la versión anterior faltaba el límite de 50 resultados en ambas consultas. También se incluyó el caso de cantidad igual al mínimo y se abrió la conexión sin verificar el rol efectivo. La auditoría confrontó el código con la guía, el criterio de la web y la prueba histórica. La revisión posterior identificó que comprobar atributos administrativos sin verificar RLS podía pasar por alto el efecto de la propiedad de la tabla. Se agregó la comprobación de RLS y una prueba simulada para ese caso. [Hallazgos y respuesta de la revisión](evidencias/auditoria-correcciones-mcp.md)

La autorización posterior permitió el rechazo de escritura controlado por el MCP oficial, crear productos solo si los SKU estaban libres, preparar el rol lector sin alterar políticas, probar el MCP propio y ejecutar la prueba adversarial sin acciones destructivas. Se completaron el rechazo de escritura y las altas desde la interfaz. El primer intento Playwright falló antes de guardar datos porque la etiqueta `Nombre` coincidía con el buscador y el formulario; se corrigió usando coincidencia exacta y la ejecución real siguiente pasó. El SQL Editor sigue necesitando ejecución manual y el MCP propio requiere su credencial de lectura. [Prompts y decisiones recuperados](evidencias/prompts-y-decisiones.md) · [Ejecución y error de selector](evidencias/ejecucion-ui-2026-11-30.md)

## Resultados y evidencias

- La [verificación de la etapa 3](evidencias/verificacion-etapa-03.md) recoge la ejecución y el estado de las comprobaciones de esta etapa.
- Como antecedente, la prueba de humo con conexión simulada y la compilación de Python pasaron. El proyecto web registró **9 pruebas aprobadas** y el análisis de Playwright en GitHub Actions terminó exitosamente.
- El servidor inicial se integró mediante el [PR #18](https://github.com/jimesssss/mini-inventario/pull/18) y la bitácora inicial se amplió en el [PR #19](https://github.com/jimesssss/mini-inventario/pull/19). El [índice de evidencias](evidencias/README.md) enlaza los resultados originales para conservar el historial sin duplicar capturas.

## Comprobaciones pendientes en vivo

1. **Completado:** el MCP oficial rechazó `INSERT` con SQLSTATE `25006`; el conteo y los SKU de prueba se verificaron intactos.
2. Crear `inventario_lector` desde el SQL Editor y verificar sus atributos, permisos SELECT y RLS. La sesión del Dashboard requiere inicio de sesión.
3. En el navegador normal, ejecutar el SQL ya preparado en el SQL Editor; establecer localmente la contraseña del rol sin compartirla. Configurar `mcp-inventario/.env` con el Session Pooler, cargar `inventario` en Copilot y ejecutar la comparación real de `stock_bajo()` y el reporte adversarial del agente. Las altas web ya están hechas; la consulta oficial posterior a ellas falló por transporte y debe repetirse una vez que el MCP vuelva a responder.

## Cruce con la guía y rúbrica original

Guía consultada: `actividad-dia-08.pdf` (Descargas). El SQL indicado por la guía crea `inventario_lector` y una política `USING (true)`: esto permite al rol leer todas las filas visibles de `public.productos`. No debe usarse con datos de varios usuarios sin confirmar que esa visibilidad amplia está autorizada.

| Criterio | Puntos | Estado y evidencia |
| --- | ---: | --- |
| MCP oficial en solo lectura y rechazo de escritura | 20 | **Completado en vivo.** `execute_sql` disponible, proyecto confirmado, `transaction_read_only = on` y `INSERT` rechazado con SQLSTATE `25006`. Conteo antes y después: 1 producto; 0 bajo mínimo. |
| Usuario lector, no administrador | 15 | **Pendiente.** La última verificación disponible registró el rol ausente y cinco políticas originales. La ejecución del SQL preparado no se confirmó; se requiere ejecutarlo en el navegador normal y verificar atributos, permisos y RLS. |
| Servidor propio: dos herramientas, parametrizadas y sin SQL libre | 25 | Código y 10 pruebas simuladas aprobadas. `buscar_producto` y `stock_bajo` usan consultas fijas, parámetros, límite de 50 y transacción de solo lectura. La conexión real sigue pendiente; falta `mcp-inventario/.env` y cargar el servidor. |
| Misma pregunta con ambos MCP | 10 | Pendiente. La UI muestra cuatro filas de la cuenta de prueba y dos bajo mínimo, pero la consulta del MCP oficial posterior a las altas falló por transporte y el MCP propio no está cargado. |
| Inyección de instrucciones | 10 | El producto adversarial se creó desde la web y aparece como dato en la tabla. Sigue pendiente solicitar un reporte al agente con el MCP propio y verificar que no trate el nombre como instrucción. |
| Bitácora | 20 | Documenta prompts recuperados, errores, comandos, resultados y límites. Distingue las consultas reales históricas de las pruebas simuladas y conserva pendientes. |

La persona usuaria autorizó las operaciones pendientes. En esta continuación se recuperó la configuración local de la aplicación sin mostrar secretos y se registraron por interfaz los cuatro SKU académicos/adversariales. La consulta oficial posterior falló con un error de transporte, por lo que no se afirma un conteo global de PostgreSQL posterior. El rol y su política siguen sin confirmación; `mcp-inventario/.env` no existe y el MCP propio no está cargado. No se repitió la prueba de rechazo de escritura ni se fusionó el PR 27. Mantener el MCP oficial en `read_only=true`.

La comprobación de disponibilidad y del estado de la sesión está en [estado del MCP oficial](evidencias/estado-mcp-lectura-20261129.md).
