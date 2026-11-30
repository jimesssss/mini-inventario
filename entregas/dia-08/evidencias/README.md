# Evidencias del Día 8 · MCP

Este índice reúne evidencia histórica, resultados de pruebas locales y el estado de la validación en vivo. Los archivos del registro usan resultados agregados, datos académicos o marcadores para evitar divulgar datos personales y credenciales.

## Esquema y alcance

La [migración de creación](../../../supabase/migrations/20261119000000_crear_productos.sql) declara las columnas `id`, `user_id`, `nombre`, `sku`, `cantidad`, `minimo` y `created_at`. El esquema permite buscar por nombre o SKU. La [migración de privilegios](../../../supabase/migrations/20261120000000_ajustar_privilegios_productos.sql) documenta los permisos de `authenticated`. El rol dedicado `inventario_lector` requiere su propia comprobación de privilegios y visibilidad de filas.

## MCP oficial de Supabase

El [registro de la conexión oficial](mcp-oficial-supabase-lectura-paso-4.md) conserva la configuración y la secuencia de autorización OAuth. La evidencia posterior en [estado del MCP oficial](estado-mcp-lectura-20261129.md#validación-en-vivo-en-copilot) confirma `transaction_read_only = on` y el rechazo controlado de escritura. Tras las altas web recientes, la consulta de conteo no devolvió resultados debido a un error de transporte; el resultado anterior no se presenta como estado actual.

## MCP propio y pruebas

- [Continuación en Codex](verificacion-codex-2026-11-30.md). Registra la consulta real con el MCP oficial, el reporte de existencias y el catálogo del servidor propio obtenido por stdio.
- [Auditoría del servidor](auditoria-correcciones-mcp.md). Describe la omisión del límite de 50 resultados, el ajuste del umbral y las verificaciones del rol y RLS.
- [Registro de diez pruebas simuladas](pruebas-mcp-propio-simuladas-paso-2.txt). La versión integrada usa `buscar_producto(nombre)`, `stock_bajo()` con `cantidad < minimo` y hasta 50 filas por herramienta. Las pruebas usaron conexiones simuladas.
- [Versión y prueba de humo del PR #18](prueba-mcp-simulada.txt). Registro de la primera versión, anterior al límite de 50 y al ajuste del criterio de stock. La prueba usó `unittest.mock` y se conservó para rastrear el cambio de comportamiento.
- [Diff histórico de implementación](cambios-pr-18.diff). Muestra el servidor y las dependencias tal como se publicaron en el PR #18.
- [Verificación de la etapa 3](verificacion-etapa-03.md). Resultados de las comprobaciones de esta etapa.
- [Prompts y decisiones](prompts-y-decisiones.md). Mensajes recuperados y alcance de sus autorizaciones.

### Prueba adversarial simulada

La [salida del ejercicio inicial](prueba-mcp-simulada.txt) registra una prueba que pasó texto adversarial a la búsqueda. La conexión simulada recibió la transacción de solo lectura y la consulta fija. El texto se mantuvo en los parámetros enlazados de Psycopg. Para acreditar la respuesta del modelo queda pendiente observar una conversación con datos académicos autorizados y registrar sus llamadas y decisiones.

## Proyecto web y GitHub Actions

La [salida histórica de npm test](npm-test.txt) registra 9 pruebas aprobadas y cero fallidas. Playwright terminó con conclusión `success` en el [PR #18](https://github.com/jimesssss/mini-inventario/pull/18/checks). El [PR #19](https://github.com/jimesssss/mini-inventario/pull/19) amplió la bitácora.

Las cuatro capturas son de páginas reales de GitHub. Documentan la versión publicada del Día 8 y el CI de la aplicación web.

1. [Diff del servidor y archivos del PR #18](capturas/01-diff-implementacion-pr-18.png)
2. [Salida de las nueve pruebas del proyecto](capturas/02-resultados-npm-test.png)
3. [Prueba simulada del servidor y texto adversarial](capturas/03-prueba-mcp-simulada.png)
4. [Ejecución exitosa de Playwright en GitHub Actions](capturas/04-ci-playwright-exitoso.png)
5. [Productos académicos y fila adversarial registrados desde la aplicación](capturas/05-productos-academicos-y-prueba-adversarial.png). La prueba real comprobó cuatro filas y dos productos bajo mínimo en la cuenta de prueba; no acredita el reporte de un agente.

La [bitácora de ejecución UI del 30 de noviembre](ejecucion-ui-2026-11-30.md) registra el resultado real, el error de selector corregido y el fallo de transporte de la consulta posterior.

La [verificación del rol lector y los conteos](rol-lector-y-conteos-2026-11-30.md) registra la ejecución en SQL Editor, sus permisos efectivos, las políticas preservadas, los conteos actuales y el bloqueo para probar la sesión del rol.
