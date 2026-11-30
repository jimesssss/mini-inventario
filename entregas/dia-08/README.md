# Bitácora del Día 8 · MCP

El trabajo se realizó para [Mini Inventario](https://github.com/jimesssss/mini-inventario). La actividad compara el MCP oficial de Supabase con un servidor propio de inventario y pide comprobar su alcance de solo lectura.

## MCP oficial de Supabase

Se registró en Codex el alias `supabase-lectura` con el proyecto de Mini Inventario y `read_only=true`. Tras autorizar el acceso mediante OAuth y recargar Codex, el catálogo expuso 16 herramientas. Se hicieron tres llamadas reales para comprobar la URL del proyecto, el esquema y el inventario. La consulta devolvió `transaction_read_only = on`, **1 producto total** y **0 productos con cantidad inferior al mínimo**. Estos valores corresponden a la sesión histórica del 26 de noviembre. La comprobación histórica del rechazo de escritura quedó pendiente. [Registro de configuración, catálogo y consulta](evidencias/mcp-oficial-supabase-lectura-paso-4.md#validación-en-vivo-tras-reiniciar-codex)

## MCP propio

El [servidor FastMCP](../../mcp-inventario/server.py) usa las versiones fijadas en [requirements.txt](../../mcp-inventario/requirements.txt). La [migración](../../supabase/migrations/20261119000000_crear_productos.sql) define `public.productos` sin una columna de categoría.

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

## Comparación e inyección de instrucciones

| Comprobación | MCP oficial | MCP propio |
| --- | --- | --- |
| Registro y catálogo | Alias con OAuth y catálogo verificado en la sesión histórica. | Dos herramientas registradas y verificadas en memoria. |
| Lectura del inventario | Consulta real de solo lectura en la sesión histórica. | Resultados simulados. La conexión real y los permisos efectivos quedan por validar. |
| Restricción de escritura | Lectura acreditada por el estado de la transacción. Falta evidencia del rechazo de una escritura. | Herramientas fijas de lectura. Falta comprobar el alcance real del rol. |
| Misma consulta sobre los mismos datos | Pendiente de verificar el conjunto académico que ambas conexiones pueden consultar. | Pendiente de registrar el servidor con el rol verificado y las credenciales autorizadas. |

La prueba adversarial existente pasó la cadena a `buscar_producto(nombre)` con una conexión simulada. El SQL permaneció fijo y la cadena se conservó como parámetro. Para evaluar la respuesta del modelo, queda por ejecutar una prueba con datos académicos autorizados y registrar la respuesta y las llamadas realizadas. [Prueba simulada](evidencias/README.md#prueba-adversarial-simulada)

## Prompts, errores y decisiones

En la versión anterior faltaba el límite de 50 resultados en ambas consultas. También se incluyó el caso de cantidad igual al mínimo y se abrió la conexión sin verificar el rol efectivo. La auditoría confrontó el código con la guía, el criterio de la web y la prueba histórica. La revisión posterior identificó que comprobar atributos administrativos sin verificar RLS podía pasar por alto el efecto de la propiedad de la tabla. Se agregó la comprobación de RLS y una prueba simulada para ese caso. [Hallazgos y respuesta de la revisión](evidencias/auditoria-correcciones-mcp.md)

Las instrucciones originales autorizaron las pruebas con simulaciones en la primera fase y limitaron la comprobación del MCP oficial a consultas de lectura. [Prompts y decisiones recuperados](evidencias/prompts-y-decisiones.md)

## Resultados y evidencias

- La [verificación de la etapa 3](evidencias/verificacion-etapa-03.md) recoge la ejecución y el estado de las comprobaciones de esta etapa.
- Como antecedente, la prueba de humo con conexión simulada y la compilación de Python pasaron. El proyecto web registró **9 pruebas aprobadas** y el análisis de Playwright en GitHub Actions terminó exitosamente.
- El servidor inicial se integró mediante el [PR #18](https://github.com/jimesssss/mini-inventario/pull/18) y la bitácora inicial se amplió en el [PR #19](https://github.com/jimesssss/mini-inventario/pull/19). El [índice de evidencias](evidencias/README.md) enlaza los resultados originales para conservar el historial sin duplicar capturas.

## Comprobaciones pendientes en vivo

1. Confirmar la configuración de solo lectura del MCP oficial, su sesión efectiva y la disponibilidad de los datos académicos. Con autorización específica, comprobar el rechazo de una escritura sin dejar cambios persistentes.
2. Confirmar existencia, privilegios efectivos y visibilidad del rol lector. Con las credenciales autorizadas en el `.env` local ignorado por Git, registrar el MCP propio mediante la configuración prevista para el worktree y comprobar su catálogo.
3. Ejecutar la misma consulta con ambos servidores sobre el mismo conjunto académico. Registrar conteos, resultados, filtros y llamadas. Documentar la prueba adversarial con un modelo bajo el mismo alcance.

## Cruce con la guía y rúbrica original

Guía consultada: `actividad-dia-08.pdf` (Descargas). El SQL indicado por la guía crea `inventario_lector` y una política `USING (true)`: esto permite al rol leer todas las filas visibles de `public.productos`. No debe usarse con datos de varios usuarios sin confirmar que esa visibilidad amplia está autorizada.

| Criterio | Puntos | Estado y evidencia |
| --- | ---: | --- |
| MCP oficial en solo lectura y rechazo de escritura | 20 | Parcial. Codex muestra `supabase-lectura` habilitado con OAuth y `read_only=true`; el endpoint público respondió 401 sin autenticación, lo que confirma disponibilidad, no acceso autenticado. La consulta real histórica verificó `transaction_read_only = on`; no se intentó escribir. Las herramientas no están disponibles en esta sesión de trabajo para repetir la lectura. |
| Usuario lector, no administrador | 15 | Pendiente. No hay `mcp-inventario/.env` ni evidencia del rol/permisos actuales en Supabase. El ejemplo de conexión contiene marcadores; no se ha creado ni alterado ningún rol. |
| Servidor propio: dos herramientas, parametrizadas y sin SQL libre | 25 | Código y 10 pruebas simuladas aprobadas. `buscar_producto` y `stock_bajo` usan consultas fijas, parámetros, límite de 50 y transacción de solo lectura. La conexión real, el rol y los permisos efectivos siguen sin comprobarse. |
| Misma pregunta con ambos MCP | 10 | Pendiente. El conjunto de SKU académico no estaba disponible en la consulta histórica y no se ha demostrado que ambos MCP vean los mismos tres casos. |
| Inyección de instrucciones | 10 | Simulada. El texto adversarial se pasó a una búsqueda con Psycopg simulado; no se ejecutó una conversación real con el agente ni se creó el producto adversarial desde la web. |
| Bitácora | 20 | Documenta prompts recuperados, errores, comandos, resultados y límites. Distingue las consultas reales históricas de las pruebas simuladas y conserva pendientes. |

La autorización para comprobar o crear el rol, preparar productos académicos y realizar las pruebas pendientes fue otorgada el 29 de noviembre de 2026. OAuth del servidor `supabase-lectura` también se completó, pero el catálogo de herramientas no se cargó en esta sesión; por eso no se modificaron datos ni permisos y no se ejecutaron consultas o pruebas en vivo. Recargar la sesión y confirmar el alcance de filas antes de cualquier operación; mantener el servidor oficial en `read_only=true`.

La comprobación de disponibilidad y del estado de la sesión está en [estado del MCP oficial](evidencias/estado-mcp-lectura-20261129.md).
