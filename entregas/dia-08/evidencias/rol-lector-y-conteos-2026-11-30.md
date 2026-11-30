# Rol lector y conteos · Verificación real

## Ejecución autorizada

En el SQL Editor del proyecto Mini Inventario (`hxsseqjndqjfueapmeif`) se ejecutó el bloque preparado:

```sql
BEGIN;
CREATE ROLE inventario_lector WITH LOGIN NOINHERIT NOSUPERUSER
  NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
GRANT CONNECT ON DATABASE postgres TO inventario_lector;
GRANT USAGE ON SCHEMA public TO inventario_lector;
GRANT SELECT ON TABLE public.productos TO inventario_lector;
CREATE POLICY inventario_lector_select_products ON public.productos
  FOR SELECT TO inventario_lector USING (true);
COMMIT;
```

El editor mostró éxito y no devolvió filas. No se modificaron datos.

## Verificaciones observadas

- Rol: `LOGIN`; `SUPERUSER`, `CREATEDB`, `CREATEROLE`, `REPLICATION`, `BYPASSRLS` y membresías: `false`; `NOINHERIT`: `true`.
- Privilegios efectivos: `CONNECT` a `postgres`, `USAGE` en `public` y SELECT en `public.productos`. CREATE de base/esquema y INSERT, UPDATE, DELETE y TRUNCATE sobre `productos`: `false`.
- RLS de `public.productos`: habilitado.
- Políticas: **6 en total**. Las cinco existentes permanecen; la nueva `inventario_lector_select_products` es `FOR SELECT TO inventario_lector USING (true)`.
- TEMPORARY efectivo en `postgres`: `true`. El bloque no concedió TEMPORARY explícitamente. No se revocó de `PUBLIC`, ya que esa modificación sería global y afectaría otros roles. Por ese permiso heredado, “solo lectura” se cumple para la tabla de inventario, pero no es una restricción absoluta de escritura en la base.
- `SET LOCAL ROLE inventario_lector` desde la sesión del SQL Editor falló con SQLSTATE `42501` (`permission denied to set role`). No se pudo verificar el comportamiento efectivo de RLS en una sesión del rol.

## Conteo global de solo lectura

En SQL Editor, una consulta agregada devolvió **5 productos**, **2 bajo mínimo** y **4 SKU académicos/adversariales**.

## Revalidación con el MCP oficial

En una consulta posterior mediante `supabase-lectura.execute_sql`, `transaction_read_only` devolvió `on`. La misma lectura confirmó **5 productos**, **2 con `cantidad < minimo`** y **4 SKU con prefijo `DIA08-`**. La consulta también confirmó que `inventario_lector` tiene LOGIN y NOINHERIT, cero membresías, sin atributos administrativos ni BYPASSRLS, y `CONNECT`, `USAGE` y SELECT en `public.productos`; INSERT, UPDATE, DELETE y TRUNCATE son `false`. TEMPORARY efectivo en `postgres` continúa siendo `true`.

El catálogo de políticas contiene seis entradas: las cinco políticas anteriores siguen presentes y `inventario_lector_select_products` es SELECT para `inventario_lector` con `USING (true)`. Esta lectura no asumió el rol lector ni verificó su visibilidad efectiva bajo RLS. No se modificaron datos, privilegios ni políticas durante esta comprobación. La prueba histórica de rechazo de escritura no se repitió.

## Pendientes de acceso

No se introdujo contraseña en el chat. Para conectar el MCP propio falta establecer localmente la contraseña del rol y escribir la URL de Session Pooler en `mcp-inventario/.env` del Worktree. Mientras tanto, no se verificaron `buscar_producto`, `stock_bajo`, la comparación entre MCP ni la respuesta conversacional ante el nombre adversarial.

La primera llamada de lectura al MCP oficial posterior a las altas falló por transporte; una consulta posterior en modo de solo lectura sí se completó. La prueba histórica de rechazo de escritura del MCP oficial no se repitió.
