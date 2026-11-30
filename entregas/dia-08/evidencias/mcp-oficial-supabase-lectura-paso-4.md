# Día 8 · Paso 4 · Registro del MCP oficial

Rama de trabajo: `dia-08-correcciones-mcp`. Referencia del proyecto: `hxsseqjndqjfueapmeif`, obtenida del host de `SUPABASE_URL` en la configuración local de Mini Inventario. Solo se mostró la referencia.

## Registro verificado

Se consultó `codex mcp list --json` antes y después del registro, filtrando la salida para mostrar nombres, estados y coincidencia con el proyecto y modo de solo lectura. El ejecutable nativo de Codex 0.172.0 permitió ejecutar la comprobación cuando el lanzador en el PATH informó que Node.js no tenía una versión activa.

Se añadió exclusivamente el bloque siguiente a la configuración global de Codex. La verificación confirmó que el contenido anterior se conservó íntegro.

```toml
[mcp_servers.supabase-lectura]
url = "https://mcp.supabase.com/mcp?project_ref=hxsseqjndqjfueapmeif&read_only=true"
```

| Servidor | Habilitado | Autenticación observada | Proyecto y solo lectura verificados |
| --- | --- | --- | --- |
| `codex_app` | No | `unsupported` | No aplica |
| `cua_repl` | Sí | `unsupported` | No aplica |
| `node_repl` | Sí | `unsupported` | No aplica |
| `supabase` | Sí | `o_auth` | Sí |
| `supabase-lectura` | Sí | `not_logged_in` | Sí |

## Punto de reanudación

El alias nuevo requiere autorización interactiva mediante `codex mcp login supabase-lectura`. Seleccionar en la pantalla de Supabase la organización que contiene el proyecto y aprobar la conexión OAuth de Codex con esa organización. Después, volver a esta conversación y verificar que el alias esté disponible.

Herramientas remotas invocadas: ninguna. Pasos de consulta al inventario: 0. El catálogo efectivo, el recuento de productos y los productos con `cantidad < minimo` quedan pendientes. La configuración confirma el modo solicitado. El comportamiento del servidor remoto todavía no se comprobó. El siguiente paso autorizado en esta etapa será revisar el catálogo y usar una sola consulta de lectura a través de `supabase-lectura` para obtener el recuento y los productos bajo el mínimo.

## OAuth confirmado y validación en vivo pendiente

El usuario reportó que `codex mcp login supabase-lectura` terminó con `Successfully logged in to MCP server 'supabase-lectura'.` También verificó con `codex mcp get supabase-lectura` que el alias está habilitado, usa `streamable_http` y conserva la referencia `hxsseqjndqjfueapmeif` y `read_only=true`.

Al retomar el Paso 4, el inventario de herramientas de esta conversación todavía no exponía el alias. **Avance:** registro verificado y OAuth confirmado por el usuario. Disponibilidad y catálogo en esta sesión, esquema real de `public.productos`, recuento y listado bajo el mínimo pendientes. Se realizaron **0 llamadas** a herramientas de Supabase. La validación se detuvo antes de consultar datos y se reanudará en esta misma conversación tras recargar Codex.

## Validación en vivo tras reiniciar Codex

El alias `supabase-lectura` quedó disponible en esta conversación. El catálogo expuso 16 herramientas: `execute_sql`, `generate_typescript_types`, `get_advisors`, `get_edge_function`, `get_notebook`, `get_project_url`, `get_publishable_keys`, `list_branches`, `list_edge_functions`, `list_extensions`, `list_migrations`, `list_notebooks`, `list_tables`, `query_logs`, `run_notebook` y `search_docs`. La inspección del catálogo cargado no requirió una llamada remota adicional. Entre las herramientas expuestas no figuraban `apply_migration` ni acciones para crear, eliminar o desplegar recursos.

Se realizaron **3 llamadas remotas**, todas por `supabase-lectura`:

| Herramienta | Llamadas | Resultado |
| --- | ---: | --- |
| `get_project_url` | 1 | URL del proyecto `https://hxsseqjndqjfueapmeif.supabase.co`, coincidente con Mini Inventario. |
| `list_tables` | 1 | Inspección detallada del esquema `public`. Confirmó `public.productos` con RLS habilitada. |
| `execute_sql` | 1 | Un SELECT devolvió `transaction_read_only = on`, **1 producto total** y **0 productos bajo el mínimo**. |

Columnas reales de `public.productos`: `id` (uuid, clave primaria), `user_id` (uuid, referencia a `auth.users.id`), `nombre` y `sku` (text), `cantidad` y `minimo` (integer, ambos no negativos) y `created_at` (timestamptz).

```sql
SELECT current_setting('transaction_read_only') AS transaccion_solo_lectura,
       count(*) AS total_productos,
       count(*) FILTER (WHERE cantidad < minimo) AS total_bajo_minimo,
       coalesce(
         jsonb_agg(jsonb_build_object(
           'nombre', nombre, 'sku', sku, 'cantidad', cantidad, 'minimo', minimo
         ) ORDER BY nombre, sku, id) FILTER (WHERE cantidad < minimo),
         '[]'::jsonb
       ) AS productos_bajo_minimo
FROM public.productos;
```

| Nombre | SKU | Cantidad actual | Cantidad mínima |
| --- | --- | ---: | ---: |
| Sin coincidencias | — | — | — |

**Avance:** conexión, proyecto, catálogo, esquema y consulta real de lectura verificados. El inventario observado aún no cumple el prerrequisito de al menos tres productos, uno bajo el mínimo. La prueba de escritura rechazada queda pendiente.
