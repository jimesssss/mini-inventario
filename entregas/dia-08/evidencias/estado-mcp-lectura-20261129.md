# Estado de conexión del MCP oficial

Comprobación realizada el 29 de noviembre de 2026 para preparar la continuación del Día 8.

- `codex mcp login supabase-lectura` completó OAuth. `codex mcp list` muestra el servidor habilitado y la URL acotada al proyecto con `read_only=true`.
- Antes de autenticar, el endpoint `https://mcp.supabase.com/mcp` respondió HTTP 401 a una petición sin credenciales; esto solo confirmó que el servicio estaba accesible.
- Aunque OAuth terminó correctamente, el catálogo de herramientas de esta sesión no expone las herramientas de Supabase/SQL. Se requiere recargar o iniciar una sesión que las cargue.
- No se ejecutó una consulta al proyecto, no se comprobó el estado actual de sus filas o roles y no se modificaron datos ni permisos.

La siguiente comprobación debe limitarse a confirmar `transaction_read_only`, las filas académicas y el alcance del rol. El servidor permanece configurado con `read_only=true`; cualquier cambio de rol o datos debe ejecutarse por un canal separado y autorizado.
