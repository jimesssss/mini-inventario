# Día 8 · Prompts originales y decisiones

Extractos literales de mensajes de la persona usuaria registrados en una sesión local de Codex del 26 de noviembre de 2026. Las líneas indicadas permiten verificar la transcripción en el historial privado. Cada cita recoge un pasaje del mensaje original. El resto se omite para mantener el anexo centrado en el Día 8.

| Línea del registro | Momento | Alcance |
| --- | --- | --- |
| 107 | Corrección del MCP propio | Ajustar las herramientas, conservar el código existente y usar datos simulados. |
| 311 | Registro del MCP oficial | Conservar las configuraciones previas y usar el alias dedicado de solo lectura. |
| 385 | Confirmación del usuario | OAuth completado; consulta real autorizada con criterio estricto. |
| 412 | Reanudación | Recargar el alias y recuperar las verificaciones pendientes. |
| 452 | Datos académicos | Preparar la web y comprobar los SKU antes del registro manual por la persona usuaria. |
| 498 | Pausa | Conservar los avances durante la auditoría de solo lectura. |

## Corrección y validación del MCP propio

Línea 107, extracto del requisito de implementación.

> - La primera herramienta debe llamarse buscar_producto(nombre).
> - La segunda herramienta debe llamarse stock_bajo().
> - Ambas herramientas deben utilizar consultas parametrizadas cuando reciban datos externos.
> - Ambas consultas deben devolver un máximo de 50 resultados.
> - Utiliza LIMIT 50 directamente en las consultas SQL.
> - Utiliza un orden determinista de resultados.
> - La consulta de stock bajo debe utilizar el criterio de cantidad inferior al mínimo, verificando los nombres reales de las columnas y su coherencia con la aplicación web.
> - Conserva las transacciones de solo lectura.
> - No agregues herramientas de escritura ni herramientas que acepten SQL libre.

Línea 107, extracto sobre alcance y atribución del hallazgo.

> Utiliza datos simulados para estas pruebas iniciales. No crees 51 productos reales en Supabase para comprobar el límite.
>
> Distingue claramente las pruebas simuladas de las pruebas reales que realizaremos posteriormente.

> Registra como hallazgo de la auditoría la ausencia del límite de 50 resultados en la implementación anterior. No inventes que fue un error de la IA si no existe evidencia de ello.

La auditoría histórica confirmó la omisión del límite en las dos consultas y dejó su autoría sin establecer. Durante la revisión, el subagente detectó que la comprobación de atributos del rol todavía permitía pasar por alto un posible caso de elusión de RLS por propiedad de la tabla. La revisión posterior confirmó que se añadió la comprobación de RLS activa y un caso simulado. [Hallazgo y revisión](auditoria-correcciones-mcp.md) · [Salida de las diez pruebas simuladas](pruebas-mcp-propio-simuladas-paso-2.txt)

## Configuración, OAuth y reanudación del MCP oficial

Línea 311, extracto de la solicitud de registro.

> 4. Registra el MCP oficial solicitado por el profesor con el nombre supabase-lectura, utilizando la referencia real del proyecto y el parámetro read_only=true.
>
> 5. Conserva los servidores MCP configurados anteriormente. No elimines ni reemplaces configuraciones de otros proyectos.
>
> 6. Comprueba el registro mediante codex mcp list.

Línea 385, extracto de la confirmación y autorización.

> Confirmo que he completado correctamente la autenticación OAuth del MCP oficial de Supabase.

> Autorizo continuar con las pruebas reales del Paso 4 del Día 8.

Línea 412, inicio del mensaje de reanudación. Se conserva la puntuación del registro.

> Hemos reiniciado y recuperado esta conversación para cargar el MCP oficial supabase-lectura.Retoma la validación en vivo del Paso 4 del Día 8.Comprueba que supabase-lectura esté disponible entre tus herramientas y que funcione correctamente.

La lectura histórica posterior a la recarga confirmó la sesión de solo lectura, con un producto total y cero con cantidad estrictamente inferior al mínimo. En ese momento, la persona usuaria había reservado la comprobación del rechazo de escritura para otro paso. [Cronología y salida de la consulta oficial](mcp-oficial-supabase-lectura-paso-4.md)

## Alcance del registro manual y pausa

Línea 452, extractos de la preparación de los datos académicos.

> Necesitamos cumplir el requisito del profesor y preparar tres escenarios de prueba: cantidad inferior, igual y superior al mínimo.

> Comprueba previamente que los SKU propuestos no estén ocupados. Si existe alguno, indícame una alternativa.
>
> No insertes productos directamente mediante SQL, scripts ni herramientas MCP.

Línea 498, extracto de la pausa.

> Por ahora, realiza exclusivamente una auditoría de solo lectura.

[Preparación académica y estado de los pasos](../README.md)
