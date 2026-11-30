# Pruebas simuladas del MCP propio · 29 de noviembre de 2026

Comando: `py -3.12 -m unittest -v test_server.py`

Resultado: **10 pruebas aprobadas, 0 fallidas** (`Ran 10 tests in 2.722s`, `OK`).

La suite simula la lectura de configuración y las conexiones PostgreSQL. Comprueba las dos herramientas, sus consultas parametrizadas, el límite y orden de resultados, la transacción de solo lectura, la identidad y privilegios del rol, RLS, TLS y el tratamiento de una entrada adversarial como dato. No se conectó a Supabase ni se modificaron datos o permisos.

La primera ejecución con el Python 3.12 del equipo no encontró `fastmcp`. Se instalaron las versiones fijadas en `mcp-inventario/requirements.txt` dentro de un entorno virtual temporal fuera del proyecto; ese entorno no se añadió al repositorio.
