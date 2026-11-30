# Día 10 · Incidente de SKU duplicado

Paquete de evidencias: [entrega-dia-10.zip](./entrega-dia-10.zip).

## Enlaces y estado

- Issue: [#24 — Validar SKU duplicado antes de enviar el formulario](https://github.com/jimesssss/mini-inventario/issues/24)
- Pull Request: [#25 — validar SKU duplicado antes de enviar](https://github.com/jimesssss/mini-inventario/pull/25).
- Aplicación: [https://mini-inventario-hbr5.onrender.com](https://mini-inventario-hbr5.onrender.com)

## Incidente y causa

Se evaluó primero el reporte A (cantidad negativa). El HTML limita cantidad y mínimo a enteros no negativos, el navegador valida esos límites y la API rechaza valores menores que cero. La migración existente también declara `CHECK (cantidad >= 0)`.

Se evaluó después el reporte B (SKU duplicado en la misma cuenta). La API maneja el error PostgreSQL `23505` como HTTP 409 y la migración existente define unicidad por propietario mediante `unique (user_id, lower(sku))`. Por tanto, el código impide persistir el duplicado; el defecto reproducible era de UX: el formulario no comprobaba la lista antes de enviar el POST/PATCH y esperaba la respuesta del servidor.

La corrección valida el SKU sin distinguir mayúsculas/minúsculas contra los productos cargados del usuario, marca el campo con un mensaje accesible y no envía la solicitud. Al editar, se excluye el producto actual. La API y la restricción de Supabase siguen siendo las defensas finales.

## Evidencia

- La prueba de interfaz simulada de Node falla antes de la corrección: esperaba que no se enviara el POST, pero observó que el contador de solicitudes aumentó (`2 !== 1`). Salida completa: [prueba-antes-de-corregir.txt](./prueba-antes-de-corregir.txt).
- Captura del flujo antes de la corrección, reproducido localmente con el JavaScript de `main` y Auth/API simuladas: ![Flujo anterior: el formulario envía el SKU repetido y la API devuelve 409](./evidencia-reproduccion.png). La ejecución está en [reproduccion-local.txt](./reproduccion-local.txt).
- La prueba Playwright local, con Auth/API simuladas, pasa y confirma que no sale ningún POST duplicado: [playwright-verde.txt](./playwright-verde.txt).
- Captura local de la validación corregida: ![Formulario que marca el SKU duplicado y evita el envío](./evidencia-corregido.png).
- `npm test`: 9/9 pruebas aprobadas; incluye validación de servidor para cantidad inválida y manejo del error `23505`.
- Se ejecutó Playwright contra la página pública de Render: la página y el JavaScript son los desplegados, el mensaje aparece y se confirma que no se envía ningún POST. Para aislar la prueba, Auth y `/api/productos` se simularon; por eso esta evidencia verifica la interfaz desplegada, no una sesión/backend real. Resultado: [render-ui-mock.txt](./render-ui-mock.txt); captura: ![Validación de SKU duplicado en la interfaz servida por Render; Auth y API simuladas](./evidencia-render-ui-mock.png).
- **Verificación autenticada en producción:** el [PR #26](https://github.com/jimesssss/mini-inventario/pull/26) añadió un smoke test opt-in que usa los secretos de prueba existentes en GitHub Actions, sin exponerlos. El [run #18](https://github.com/jimesssss/mini-inventario/actions/runs/45953128990) pasó 5 pruebas de flujo autenticado contra Supabase, 1 prueba de interfaz simulada y 1 contra Render: inició sesión en Supabase, creó un producto sintético, confirmó que el SKU duplicado (con distinta capitalización) muestra el error y no genera un segundo POST, y verificó la eliminación del producto temporal. Captura recortada del formulario real: ![Rechazo autenticado del SKU duplicado en Render](./evidencia-render-autenticada.png).

**Verificación de Supabase:** una consulta `SELECT` de solo lectura encontró 1 fila en `public.productos`, 0 cantidades negativas y 0 grupos con SKU repetido por usuario (comparación con `lower(sku)`). La consulta de esquema confirmó la restricción `productos_cantidad_no_negativa` (`CHECK (cantidad >= 0)`) y el índice único `productos_user_id_sku_unico`. No había filas existentes que corregir ni se modificó el esquema. La prueba de producción creó después un registro sintético y confirmó su eliminación y ausencia residual.

**Límite de evidencia de producción:** la prueba autenticada confirma el comportamiento del servicio durante esa ejecución. El incidente histórico para un usuario sigue sin evidencia directa. Se revisó Render en el rango disponible de 7 días: los logs muestran arranques y despliegues, no solicitudes de productos; la opción **Request logs** aparece deshabilitada para este servicio. Por eso no hay un log histórico que atribuir a un cliente. El smoke test usó un registro sintético y confirmó su limpieza; la captura autenticada muestra solo el formulario, sin listar otros productos.

## Alcance de las comprobaciones

| Comprobación | Entorno | Resultado acreditado |
| --- | --- | --- |
| Rojo previo | Node con interfaz y API simuladas | El envío duplicado aumentó el contador y falló la aserción. |
| Verde posterior | Playwright local con sesión y API simuladas | Apareció el error en el campo y el contador de altas quedó en cero. |
| Interfaz publicada | Playwright contra Render con Auth y API simuladas | La interfaz desplegada rechazó el envío. |
| Prueba autenticada | GitHub Actions contra Render y Supabase | La cuenta de prueba inició sesión, el caso de SKU duplicado se bloqueó y el producto temporal se eliminó. |

La entrega conserva un rojo previo de Node y un verde posterior de Playwright. Un Playwright rojo anterior al arreglo queda sin acreditar. La captura y el informe de GitHub corresponden al verde autenticado. [Rojo de Node](./prueba-antes-de-corregir.txt) · [Verde local](./playwright-verde.txt) · [Run autenticado](https://github.com/jimesssss/mini-inventario/actions/runs/45953128990)

## Cierre del ciclo

- **Aprendizaje:** la restricción de servidor/base de datos protege la integridad, pero la interfaz debe detectar errores previsibles antes de enviar la solicitud.
- **Siguiente requisito:** conservar la cuenta de CI dedicada y volver a ejecutar el smoke test opt-in si cambia el flujo de autenticación, el formulario o el despliegue de Render.
- **Delegaría:** una revisión independiente de accesibilidad y de la unicidad por propietario frente a los requisitos comerciales.
- **Seguiría revisando:** despliegue de Render, ejecución de las pruebas E2E con las credenciales de CI y que las respuestas 409 continúen cubriendo carreras entre solicitudes.

## Bitácora obligatoria

El prompt clave se conserva como resumen contemporáneo. Su formulación literal sigue sin localizarse.

- **Prompt clave:** completar el Día 10 evaluando los reportes de cantidad negativa y SKU duplicado, y corregir el caso aplicable con evidencia.
- **Decisión y causa encontrada:** la cantidad negativa ya estaba rechazada en formulario/API/SQL; para SKU la persistencia también estaba protegida. Se enfocó el cambio en impedir el envío innecesario desde la interfaz, sin afirmar que hubiera corrupción de datos.
- **Error de prueba detectado:** el primer Playwright usó `getByLabel('SKU')`, que coincidía tanto con el buscador como con el campo del formulario. Playwright reportó strict mode; se corrigió limitando el selector al formulario. La reproducción y las capturas antes/después usan una API simulada, no modifican datos.
- **Comando aprobado:** `npm test` (9/9), Playwright local y `npx playwright test --config=playwright.production.config.js` en el CI del PR #26 (1/1 producción). La prueba de producción usa los secretos de Actions; no se copiaron ni imprimieron credenciales. La primera ejecución TDD de `npm test` falló antes de la corrección como se esperaba.
- **Limpieza y privacidad:** la prueba creó un producto con SKU aleatorio y lo eliminó con el mismo token del propietario; el helper verificó que ya no quedara ninguna fila coincidente. La captura se limita al formulario y no incluye el inventario.
- **Logs:** en Render se revisó el rango de 7 días; solo aparecen mensajes de arranque/despliegue y **Request logs** está deshabilitado. No se inventó ni se atribuyó un evento histórico.
- **Comprobación:** el test autenticado confirma el rechazo del duplicado antes del POST contra la app/API de Render y Supabase reales; Render salud respondió HTTP 200. Las consultas `SELECT` previas confirmaron las restricciones y no se ejecutó SQL destructivo.

## Cruce con la guía y rúbrica original

Guía consultada: `actividad-dia-10.pdf` (Descargas). Se eligió el reporte de SKU duplicado porque el reporte de cantidad negativa ya estaba bloqueado en HTML, API y PostgreSQL.

| Criterio | Puntos | Estado y evidencia |
| --- | ---: | --- |
| Reproducción y diagnóstico en producción | 15 | Parcial. La reproducción previa usa Auth/API simuladas y la captura autenticada corresponde al flujo corregido. Render no tenía Request logs habilitados; no hay evidencia atribuible de un incidente histórico de usuario. |
| Issue con pasos, causa y aceptación | 10 | Acreditado por el [issue #24](https://github.com/jimesssss/mini-inventario/issues/24). |
| Prueba de regresión: roja antes, verde después | 20 | Parcial. La roja previa es una prueba de interfaz de Node con API simulada (`2 !== 1`), no una roja de Playwright. Playwright local y la prueba de interfaz publicada en Render pasaron con Auth/API simuladas; el job de producción pasó con sesión real. |
| Corrección en web y base de datos | 15 | Acreditado sin migración nueva: la web bloquea el duplicado antes del POST; la API devuelve 409 y la restricción existente `unique (user_id, lower(sku))` protege la base. La consulta histórica no encontró filas inválidas que reparar. |
| Producción: CI verde y URL pública rechaza el caso | 20 | Acreditado por el [run #18](https://github.com/jimesssss/mini-inventario/actions/runs/45953128990): la prueba autenticada en Render/Supabase creó un producto sintético, rechazó el duplicado y confirmó su limpieza. |
| Bitácora y cierre | 20 | Acreditado: aprendizaje, siguiente requisito, delegación, aspectos a seguir revisando, error de selector y limpieza están documentados arriba. |

## Artefactos recuperados de GitHub Actions

El run #18 aún conservaba sus artefactos al 29 de noviembre de 2026; expiraban el 11 de diciembre. Se descargaron sin reejecutar pruebas:

- [Índice y hashes del artefacto recuperado](evidencias-actions-run-45953128990/README.md).
- El `playwright-report.json` registra seis pruebas aprobadas del job general: cinco de flujo con Supabase real y una de interfaz simulada. El job adicional de producción aprobó una prueba que inició sesión, creó y limpió un producto sintético en el Render autorizado.
- El PNG recuperado de producción tiene el mismo SHA-256 que `evidencia-render-autenticada.png`; se conserva el artefacto original, pero no se presenta como una captura nueva.

No hubo un Playwright rojo previo acreditado: la prueba roja archivada es de Node. Tampoco se atribuye el incidente a un usuario real sin logs históricos.
