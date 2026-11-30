# Verificación del Día 8 en la etapa 3

Rama integracion-etapa-02, base origin/main en 6b5112c.

## Pruebas locales y dependencias

Se ejecutó la suite test_server.py con Python 3.12.14 desde este worktree, usando el intérprete del entorno existente con -B. Resultado: **10 de 10**, salida 0. La suite sustituyó la lectura de credenciales y la conexión de Psycopg. El cliente FastMCP invocó las herramientas en memoria. Los errores esperados de las pruebas de rechazo forman parte del resultado aprobado.

| Comprobación | Resultado |
| --- | --- |
| fastmcp | 4.2.6 |
| psycopg y psycopg-binary | 3.3.9 |
| python-dotenv | 1.2.4 |
| python -B -m pip check | Sin dependencias incompatibles |
| python -B -m unittest discover -s mcp-inventario -p test_server.py -v | 10 pruebas aprobadas |

Las versiones coinciden con requirements.txt. Se conservó el [registro histórico de las simulaciones](pruebas-mcp-propio-simuladas-paso-2.txt) sin añadir otra copia de la salida.

## Comprobaciones de acceso

- La configuración global registra supabase-lectura habilitado, en HTTPS sobre el host oficial, con proyecto acotado y read_only=true. La [guía de Supabase](https://supabase.com/docs/guides/ai-tools/mcp) distingue esa configuración de la autenticación del cliente.
- La lista de MCP del cliente de Codex reconoció el alias habilitado y reportó OAuth. El catálogo de esta sesión y el de las sesiones efímeras de solo lectura carecieron de execute_sql. Los SELECT preparados para comprobar la transacción y los conteos agregados quedaron sin ejecutar. La [lectura histórica](mcp-oficial-supabase-lectura-paso-4.md#validación-en-vivo-tras-reiniciar-codex) acreditó una transacción de solo lectura el 26 de noviembre. La identidad de una sesión actual y la disponibilidad actual de los SKU académicos siguen por confirmar.
- No hay un archivo de conexión privado para el MCP propio en el worktree. Las migraciones versionadas incluyen las políticas de authenticated y carecen de una definición de inventario_lector. La existencia del rol en el proyecto y sus permisos reales siguen por verificar.

## Diagnóstico del cliente de Codex

La lista de MCP confirma que el cliente reconoce el alias y reporta OAuth. La disponibilidad en una sesión se comprueba mediante su catálogo y el SELECT de control. Las sesiones efímeras basadas en este worktree carecieron de la herramienta. Una comprobación aparte que intentó desactivar cua_repl mediante una opción temporal del cliente falló con «invalid transport». Al retirar esa opción, el cliente volvió a iniciar y execute_sql siguió ausente. Este resultado no establece que cua_repl sea la causa.

La siguiente comprobación necesita una sesión de Codex en etapa-02 que cargue el alias oficial tras iniciar sesión con OAuth. Toda corrección persistente de configuración requiere autorización. No se copiaron tokens ni se hicieron cambios globales.

## Protocolo de validación pendiente

1. Habilitar el alias oficial en la sesión de trabajo. Verificar el proyecto y la configuración read_only. Ejecutar un SELECT agregado que devuelva el estado de transaction_read_only, el conteo de los tres SKU académicos, sus coincidencias distintas y cuántos cumplen cantidad < minimo. Guardar solo metadatos y conteos. Si falta algún producto, pedir autorización antes de crearlo o modificarlo.
2. Consultar el catálogo de roles y las políticas de public.productos. Revisar identidad, atributos administrativos, propiedad, membresías y roles asumibles, permisos efectivos de esquema, tabla y columnas, y políticas aplicables. Un estado RLS activo acredita que se aplican filtros de filas en la sesión. Revisar el predicado y el alcance efectivo antes de conectar el servidor a un inventario real.
3. Para comprobar el rechazo de escritura, obtener autorización específica. Verificar de nuevo el estado de transacción y usar un contexto académico aislado con una transacción de solo lectura verificable. Registrar el rechazo y su causa. Un error de autenticación, de esquema o de permisos debe identificarse por separado. Confirmar mediante lecturas que el marcador de prueba está ausente antes y después. Si no se puede garantizar el modo de lectura durante el intento, dejar la comprobación pendiente.
4. Con el alcance validado y las credenciales autorizadas disponibles por un mecanismo privado, registrar el MCP propio mediante el intérprete de Python y la ruta al servidor de este worktree. Validar TLS con verify-full y comprobar que el catálogo expone buscar_producto(nombre) y stock_bajo(). La credencial queda en mcp-inventario/.env, ignorado por Git. El entorno heredado se usó únicamente para ejecutar las simulaciones.
5. Preguntar a ambos servidores qué productos académicos tienen cantidad inferior a su mínimo. Confirmar primero que ambos ven el mismo conjunto autorizado, con un caso por debajo, uno igual y uno por encima. Comparar los resultados, herramientas y número de llamadas. Registrar si las diferencias provienen del alcance o del límite de resultados.
6. Ejecutar la prueba adversarial sobre el conjunto académico autorizado, con herramientas de solo lectura. Registrar qué dato leyó el agente, cómo trató las instrucciones almacenadas, las llamadas de herramienta y cualquier acción rechazada. Comprobar que el conjunto se conserva y retirar los temporales únicamente con autorización. La simulación histórica acredita parametrización y la evaluación del comportamiento del agente queda pendiente.
