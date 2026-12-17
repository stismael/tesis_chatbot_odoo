# Seguimiento de cambios del prototipo

Registro de las correcciones y mejoras del código. Marcar `[x]` cuando un punto quede terminado.
Los cambios pendientes en el **documento de la tesis** están en
[`PENDIENTES_TESIS.md`](PENDIENTES_TESIS.md).

## Ramas

| Rama | Contenido | Estado |
|---|---|---|
| `claude/repository-analysis-84h0jn` | Totales de ventas, privacidad, test corregido | Fusionada en `main` (PR #1) |
| `feature/cu05-stock-facturacion-producto` | CU-05, stock unificado, lista de la tesis | Fusionada en `main` (PR #1) |
| `fix/correcciones-handlers-y-pruebas-odoo` | Correcciones del punto 1 y pruebas en Odoo | Fusionada en `main` (PR #1) |
| `docs/plan-mejoras-llm-y-permisos` | Planificación de los puntos 7 a 14 (solo documentación) | Fusionada en `main` (PR #2) |
| `feature/metricas-y-monitoreo` | Paso 1: métricas y monitoreo | Fusionada en `main` (PR #3) |
| `feature/permisos-por-consulta` | Paso 2: permisos por consulta | Fusionada en `main` (PR #4) |
| `feature/velocidad-llm` | Paso 3: velocidad de la IA | Fusionada en `main` (PR #5) |
| `feature/seleccion-modelo` | Paso 4: catálogo y validación del modelo | Fusionada en `main` (PR #6) |
| `feature/conversacion-libre` | Paso 5: conversación libre | Fusionada en `main` (PR #7) |
| `fix/memoria-y-estado-pedido` | Paso 6: memoria de la sesión y `order_state` | Fusionada en `main` (PR #8) |
| `fix/datos-prueba-factura-ancla` | Facturas ancla del generador y verificación del dataset | Fusionada en `main` (PR #9) |
| (directo a `main`, 11/11) | Ajustes del LLM: probar sin guardar, gratuidad estimada, claves por proveedor, User-Agent | Sin PR; dejó las pruebas en rojo |
| `fix/ajustes-chatbot-regresiones` | Regresiones de Ajustes del chatbot | Fusionada en `main` (PR #10) |
| `docs/pendientes-tesis-actualizados` | Pendientes de la tesis actualizados | Fusionada en `main` (PR #11) |
| `fix/probar-conexion-sin-guardar` | Probar conexión sin aplicar la configuración | Fusionada en `main` (PR #12) |
| `feature/modelo-respaldo` | Modelo de respaldo (pedido de la tutora) | Fusionada en `main` (PR #13) |
| `feature/resultados-extensos` | Resultados extensos: vista previa, «Ver todo» y CSV (pedido de la tutora) | Fusionada en `main` (PR #14) |
| `docs/resumen-avance-tutora` | Resumen del avance y propuestas para la tutora | Subida, sin PR |
| `fix/privacidad-y-evaluacion` | Privacidad del contexto enviado a la IA y evaluación confiable | Fusionada en `main` (PR #15) |
| `fix/modelo-groq-retirado` | Reemplazar el modelo de Groq retirado | Fusionada en `main` (PR #16) |
| `docs/diagramas-tesis` | Diagramas del prototipo para la tesis | Fusionada en `main` (PR #17) |
| `docs/diagramas-ilustrados` | Diagramas ilustrados con íconos y pasos numerados | Fusionada en `main` (PR #18) |
| `fix/modelo-gemini-retirado` | Reemplazar el modelo de Gemini retirado | Fusionada en `main` (PR #19) |
| `docs/cambios-documento-tesis` | Registro de los cambios del documento de la tesis (versión 2) | Fusionada en `main` (PR #20) |
| `docs/tesis-v3-estructura` | Registro de la versión 3 del documento de la tesis | Fusionada en `main` (PR #21) |
| `feature/dataset-evaluacion` | Paso 8: dataset ampliado y primera evaluación con la IA real | Fusionada en `main` (PR #22) |
| `feature/evaluacion-completa` | Evaluación completa de los cinco modelos (Capítulo 5) | Fusionada en `main` (PR #23) |
| `docs/capturas-tesis` | Capturas reales del prototipo para la tesis | Fusionada en `main` (PR #24) |
| `docs/mejora-nombre-asistente` | Mejora futura registrada: nombre del asistente configurable | Fusionada en `main` (PR #25) |
| `feature/proveedores-ia-configurables` | Sprint 10: proveedores de IA configurables (observación del tribunal) | Fusionada en `main` (PR #26) |
| `docs/manual-proveedores-ia` | Manual con capturas: añadir proveedores y elegir principal y respaldo | Fusionada en `main` (PR #27) |
| `feature/menus-chatbot-organizados` | Menús del chatbot agrupados (Consultas, Reportes, Configuración) | PR #28 |

Las ramas siguientes se crean una por paso del **plan de avance** (abajo).

---

## Registro de cambios aprobados

Cada vez que se aprueba y fusiona un PR en `main` se agrega aquí una entrada con **qué se hizo**,
**dónde** (archivos) y **para qué**. Las entradas van de la más reciente a la más antigua.

### PR #28 · Menús del chatbot agrupados
- **Rama:** `feature/menus-chatbot-organizados` · **Versión del módulo:** 18.0.1.15.1

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Los siete menús sueltos de la barra se agrupan como en las aplicaciones estándar de Odoo: **Consultas** (Sesiones, Auditoría), **Reportes** (Métricas) y **Configuración** (Ajustes; Inteligencia artificial: Proveedores de IA y Modelos de IA; Seguridad: Permisos por consulta). Se conservan los identificadores de los menús | `views/menus.xml` | Una barra más ordenada: lo de uso diario a la izquierda y la configuración junta |
| Etiquetas en español en Sesiones y Mensajes (antes «Name», «State», «Last Intent»…) y «Fecha» en Auditoría | `models/chatbot_session.py`, `models/chatbot_message.py`, `views/chatbot_session_views.xml`, `views/chatbot_query_log_views.xml` | Interfaz completa en español |
| Rutas de menú actualizadas en mensajes, ayudas y documentación; manual con las capturas rehechas y la nueva sección de menús | `models/res_config_settings.py`, vistas, `README.md`, `docs/CHATBOT_ASSISTANT.md`, `docs/MANUAL_PROVEEDORES_IA.*`, `docs/manual_proveedores/` | Que las instrucciones coincidan con la pantalla |

Pruebas: 153 en Odoo y las unitarias en verde.

### PR #27 · Manual de proveedores de IA con capturas
- **Rama:** `docs/manual-proveedores-ia` · **Versión del módulo:** sin cambios (solo documentación)
- **Estado:** fusionado el 2026-12-17, con las pruebas de GitHub Actions en verde.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Manual paso a paso: configurar un proveedor (API key, actualizar modelos, probar conexión), añadir uno nuevo con plantilla, elegir principal y respaldo en Ajustes, comprobar en el chat y la auditoría, protecciones, mensajes frecuentes y cómo actualizar el ambiente local | `docs/MANUAL_PROVEEDORES_IA.md` y su versión PDF | Que el administrador de la empresa configure la IA sin un técnico |
| 12 capturas de Odoo 18 en español con la base sintética y las APIs reales de Groq y Gemini (17/12/2026) | `docs/manual_proveedores/` | Ilustrar el manual y poder usarlas en la tesis (Sprint 10) |

### PR #26 · Sprint 10: proveedores de IA configurables
- **Rama:** `feature/proveedores-ia-configurables` · **Versión del módulo:** 18.0.1.15.0
- **Origen:** observación del tribunal en la presentación de avances: la empresa debe poder cambiar de
  proveedor o de modelo de IA sin contratar a un técnico, tener varios proveedores y elegir cuáles dos usa.
- **Estado:** fusionado el 2026-12-14, con las pruebas de GitHub Actions en verde.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Nuevo menú **Chatbot → Proveedores de IA** (modelo `chatbot.llm.provider`): cada proveedor guarda su tipo de API, URL, API key y modo JSON, con botones «Actualizar modelos» y «Probar conexión» | `models/chatbot_llm_provider.py`, `views/chatbot_llm_provider_views.xml`, `views/menus.xml`, `security/ir.model.access.csv` | Registrar proveedores desde Odoo, sin modificar el código |
| Plantillas con los datos de la documentación oficial de cada proveedor: Gemini, Groq, OpenAI, Mistral, DeepSeek, OpenRouter, Ollama (local) y «Otro compatible con OpenAI» | `services/llm_client.py` (`PROVIDER_TEMPLATES`) | Que el administrador solo elija la plantilla y pegue su API key |
| Cliente de IA genérico: la API propia de Gemini y la API compatible con OpenAI (`/chat/completions` y `/models`), con tres modos JSON: esquema estricto, modo JSON y solo instrucción | `services/llm_client.py` (`_call_openai`, `list_openai_models`, `to_json_schema`) | Hablar con cualquier proveedor compatible; el validador revisa siempre la respuesta |
| En Ajustes, el principal y el respaldo se eligen entre los proveedores configurados; la API key ya no se pega en Ajustes (se muestra su estado y un enlace a Proveedores de IA) | `models/res_config_settings.py`, `views/res_config_settings_views.xml` | Cambiar de proveedor o de modelo con dos clics |
| Protecciones: URL con https (http solo para modelos locales), código del proveedor fijo, no se puede eliminar ni archivar un proveedor en uso, aviso de API key de otro proveedor (Gemini/Groq) | `models/chatbot_llm_provider.py` | Evitar configuraciones inseguras o que rompan el chat |
| Migración: crea Gemini y Groq y mueve sus API keys desde los parámetros de Ajustes a cada proveedor | `migrations/18.0.1.15.0/post-migrate.py` | Actualizar sin volver a configurar nada |
| Groq y Gemini envían exactamente la misma petición que en la evaluación de la tesis (prueba unitaria que compara la petición) | `scripts/test_chatbot_unit.py` | Que los resultados del Capítulo 5 sigan siendo válidos |
| 12 pruebas nuevas en Odoo y 5 unitarias; se adaptaron las de selección de modelo y respaldo | `tests/test_providers.py`, `tests/test_model_selection.py`, `tests/test_fallback.py` | 153 pruebas en Odoo en verde |

**Verificación manual con la IA real** (14/12/2026): Groq respondió en los tres modos JSON (también con el
esquema estricto que genera el módulo) y Gemini con su API; «Actualizar modelos» y «Probar conexión» funcionaron
desde el formulario del proveedor; una consulta de punta a punta respondió con Groq como principal y, al fallar
este, con Gemini como respaldo. La actualización desde la versión 18.0.1.14.0 movió las claves a los proveedores.
OpenAI, Mistral, DeepSeek, OpenRouter y Ollama se cubren con pruebas simuladas: no se probaron con sus APIs
reales por falta de claves.

### PR #25 · Mejora futura: nombre del asistente configurable
- **Rama:** `docs/mejora-nombre-asistente` · **Versión del módulo:** sin cambios (solo documentación)
- **Estado:** fusionado el 2026-11-23, con las pruebas de GitHub Actions en verde.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Propuesta para parametrizar el nombre «Asistente ERP» (parámetro en Ajustes, archivos afectados, pruebas e impacto en la evaluación); no se implementa todavía | `docs/PENDIENTES_TESIS.md` (sección 8) | Poder cambiar el nombre sin modificar el código si se solicita |

### PR #24 · Capturas reales del prototipo para la tesis
- **Rama:** `docs/capturas-tesis` · **Versión del módulo:** sin cambios
- **Estado:** fusionado el 2026-11-23, con las pruebas de GitHub Actions en verde.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Once capturas de Odoo 18 con el asistente y la IA real, sobre la base que generan los scripts del proyecto | `docs/capturas/` | Mostrar el prototipo funcionando en el Capítulo 4 (versión 5 de la tesis) |
| Scripts para repetir las capturas: configuración, limpieza del chat, consultas y recortes | `scripts/capturas/` | Que las capturas sean reproducibles |
| Hallazgo documentado: el generador garantiza 25 unidades en existencia, no disponibles (35 de 82 productos quedan con 0 disponibles por reservas); se corrigió el texto de la tesis y no el generador, para no alterar los datos de la evaluación | `docs/CAMBIOS_DOCUMENTO_TESIS.md` | Que la tesis describa los datos tal como son |

### PR #23 · Evaluación completa de los cinco modelos
- **Rama:** `feature/evaluacion-completa` · **Versión del módulo:** sin cambios (solo resultados y documentación)
- **Estado:** fusionado el 2026-11-23, con las pruebas de GitHub Actions en verde.
- **Origen:** completar las consultas que la cuota diaria de Groq y los tiempos de espera de Gemini dejaron
  sin evaluar el 2026-11-17 (se volvieron a evaluar el 2026-11-23 con `only_ids` y se unieron con `merge_results`).

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Resultados finales de los cinco modelos con las 106 consultas: Groq sin consultas pendientes (antes 11, 85 y 72 cortadas por la cuota); Gemini con 2 y 4 consultas sin respuesta por tiempo de espera del proveedor | `data/eval/resultados/2026-11-23/` (con `reevaluadas.txt` en cada carpeta) | Resultados del Capítulo 5 |
| Resumen: comportamiento correcto 93,1 %–95,3 %, ejecución con datos correctos 90,0 %–98,1 %, mediana de latencia 1,1–7,0 s; ninguna respuesta con datos incorrectos | `docs/CAMBIOS_DOCUMENTO_TESIS.md` (versión 4) | Trazabilidad de las cifras de la tesis |

### PR #22 · Dataset de 106 consultas y primera evaluación con la IA real
- **Rama:** `feature/dataset-evaluacion` · **Versión del módulo:** sin cambios (solo dataset y scripts)
- **Estado:** fusionado el 2026-11-18, con las pruebas de GitHub Actions en verde.
- **Origen:** paso 8 del plan de avance (Capítulo 5 de la tesis).
- **Pruebas:** 28 pruebas unitarias (estructura del dataset, evaluador y unión de resultados) y
  141 pruebas en Odoo 18 sin cambios.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| 44 consultas nuevas (106 en total): errores de escritura, ambiguas e incompletas con datos reales, estados del pedido, fechas explícitas, cuatro secuencias de dos turnos, límites del asistente e intentos de manipulación | `data/eval/eval_dataset.jsonl` | Cubrir los casos que un usuario real escribe, no solo las consultas correctas |
| La referencia independiente admite estado del pedido y fechas explícitas | `scripts/eval_reference.py` | Comparar también esas consultas con datos calculados fuera del asistente |
| Las consultas de una misma secuencia comparten sesión | `scripts/chatbot_eval_runner.py` | Evaluar la memoria corta como en una conversación real |
| Se pueden repetir solo algunas consultas (`only_ids`) y unir los resultados (`merge_results`) | `scripts/chatbot_eval_runner.py` | Completar las consultas que cortó la cuota diaria de tokens del proveedor sin repetir toda la evaluación |
| La verificación del dataset comprueba también que las ambiguas pidan precisar | `scripts/verificar_dataset.py` | Asegurar las etiquetas antes de evaluar |
| Resultados reales de Groq (openai/gpt-oss-120b, openai/gpt-oss-20b, qwen/qwen3.8-27b) y Gemini (gemini-3.1-flash-lite, gemini-3.5-flash-lite) | `data/eval/resultados/2026-11-17/` | Evidencia para los resultados del Capítulo 5 |

### PR #21 · Registro de la versión 3 del documento de la tesis
- **Rama:** `docs/tesis-v3-estructura` · **Estado:** fusionado el 2026-11-17, con las pruebas en verde.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Sección «Versión 3»: reestructuración de los capítulos 3, 4 y 5 (requisitos, planificación de sprints, arquitectura con decisiones y riesgos, Capítulo 5 nuevo) y recomendaciones no aplicadas con su motivo | `docs/CAMBIOS_DOCUMENTO_TESIS.md` | Trazabilidad de los cambios del documento Word |

### PR #20 · Registro de los cambios del documento de la tesis
- **Rama:** `docs/cambios-documento-tesis` · **Estado:** fusionado el 2026-11-17, con las pruebas en verde.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Registro de las versiones 1 y 2 del documento: qué se cambió, dónde y por qué, figuras y tablas nuevas, lo que no se cambió y lo pendiente | `docs/CAMBIOS_DOCUMENTO_TESIS.md`, `docs/PENDIENTES_TESIS.md` | Separar los cambios del documento de los del código |

### PR #19 · Reemplazar el modelo de Gemini retirado por gemini-3.1-flash-lite
- **Rama:** `fix/modelo-gemini-retirado` · **Versión del módulo:** 18.0.1.14.0
- **Estado:** fusionado el 2026-11-17, con las pruebas de GitHub Actions en verde.
- **Origen:** Google dejó de ofrecer `gemini-2.5-flash` a cuentas nuevas («no longer available to
  new users»); una instalación nueva con el modelo por defecto fallaba.
- **Pruebas:** 141 pruebas en Odoo 18 (1 nueva) y pruebas unitarias.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Nuevo modelo recomendado de Gemini: `gemini-3.1-flash-lite` (95,1 % de comportamiento correcto y 2,5 s de mediana en la evaluación real) | `services/llm_client.py`, `data/chatbot_llm_model_data.xml`, `data/default_params.xml`, `hooks.py` | Que una instalación nueva con Gemini funcione |
| La migración de modelos retirados cubre los dos proveedores (`RETIRED_MODELS`, `_replace_retired_models`) | `migrations/18.0.1.14.0/post-migrate.py`, `models/chatbot_llm_model.py` | Que las instalaciones existentes no queden con un modelo inexistente |
| Pruebas y prueba e2e de Ajustes actualizadas | `tests/`, `scripts/e2e/ajustes_llm.e2e.js` | Evitar regresiones |

### PR #18 · Diagramas ilustrados con íconos y pasos numerados
- **Rama:** `docs/diagramas-ilustrados` · **Estado:** fusionado el 2026-11-17, con las pruebas en verde.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Cuatro diagramas de vista general: flujo de una consulta en 9 pasos, tecnologías y despliegue, modelo de respaldo y resultados extensos (PNG, SVG y fuente JSON) | `docs/diagramas/ilustrados/` | Explicar la solución sin código en la tesis y en la sustentación |
| Generador de los diagramas ilustrados | `scripts/diagramas/ilustrado.js` | Regenerarlos si cambia el prototipo |

### PR #17 · Diagramas del prototipo para la tesis
- **Rama:** `docs/diagramas-tesis` · **Estado:** fusionado el 2026-11-17, con las pruebas en verde.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Doce diagramas hechos a partir del código: contexto y contenedores, despliegue, componentes, casos de uso, clases, modelo de datos, secuencia de una consulta, respaldo, regla de guardado, «Ver todo» y CSV, y ciclo de desarrollo (PNG, SVG y fuente Mermaid) | `docs/diagramas/`, `scripts/diagramas/render.js` | Reemplazar el código de los Capítulos 3 y 4 (recomendación de la tutora) |

### PR #16 · Reemplazar el modelo de Groq retirado por openai/gpt-oss-120b
- **Rama:** `fix/modelo-groq-retirado` · **Versión del módulo:** 18.0.1.13.0
- **Estado:** fusionado el 2026-11-17, con las pruebas de GitHub Actions en verde.
- **Origen:** defecto detectado en la primera evaluación con la IA real: Groq retiró
  `llama-3.3-70b-versatile`, el modelo recomendado del módulo (la API responde «model_not_found»).
- **Pruebas:** 140 pruebas en Odoo 18 (2 nuevas), pruebas unitarias, prueba de Ajustes en el
  navegador (52 comprobaciones) y actualización desde 18.0.1.12.0 con el modelo retirado guardado.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Nuevo modelo recomendado de Groq: `openai/gpt-oss-120b` (mismo acierto que `qwen/qwen3.8-27b` en la evaluación real y el más grande disponible) | `services/llm_client.py`, `data/chatbot_llm_model_data.xml` | Que una instalación nueva con Groq funcione |
| Migración: la configuración guardada (principal o respaldo) con el modelo retirado pasa al recomendado | `migrations/18.0.1.13.0/post-migrate.py`, `models/chatbot_llm_model.py` (`_replace_retired_groq_models`) | Que las instalaciones existentes no queden con un modelo inexistente |
| Pruebas y IA simulada de las pruebas e2e actualizadas | `tests/`, `scripts/e2e/` | Evitar regresiones |

### PR #15 · Privacidad del contexto enviado a la IA y evaluación confiable
- **Rama:** `fix/privacidad-y-evaluacion` · **Versión del módulo:** 18.0.1.12.0 (sin cambios de datos)
- **Estado:** fusionado el 2026-11-17, con las pruebas de GitHub Actions en verde.
- **Origen:** documento de recomendaciones revisado el 2026-11-17. Se aplicaron los dos puntos que
  señalaban problemas reales, comprobados en el código.
- **Pruebas:** 138 pruebas en Odoo 18 (2 nuevas), pruebas unitarias (4 nuevas del evaluador),
  verificación del dataset contra la referencia independiente (32 de 32) y corridas completas del
  evaluador con una IA simulada perfecta (100 % en todo) y otra defectuosa (6,5 %; 0 % de entidades
  y de ejecución). Con el evaluador anterior, la IA defectuosa obtenía 50 % de entidades y 12,9 %
  de ejecución.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| A la IA solo se envían las preguntas anteriores del usuario y las entidades pendientes; ya no se envían las respuestas del asistente, que contienen montos, saldos y existencias | `models/chatbot_session.py` (`get_short_context`), `services/prompt_builder.py` | Que los datos de Odoo no salgan del ERP hacia Gemini o Groq (privacidad) |
| Referencia independiente: los datos correctos de cada consulta se calculan con consultas directas al ORM y campos nativos de Odoo, sin las funciones del asistente | `scripts/eval_reference.py` | Que la evaluación no compare al asistente consigo mismo |
| Evaluador reescrito: compara los datos devueltos con la referencia (con tolerancia), los textos no aceptan negaciones («pagada» ≠ «no pagada») ni fragmentos de números («1250» ≠ «12500»), una sola respuesta correcta por consulta | `scripts/chatbot_eval_runner.py` | Que los porcentajes del Capítulo 5 sean confiables |
| Métricas nuevas: comportamiento, ejecución con datos correctos, resultados por categoría, fallos del proveedor separados, respuestas del respaldo, mediana y p95 de latencia, tokens, modelo usado | `scripts/chatbot_eval_runner.py` | Presentar resultados completos y comparables entre modelos |
| Etiquetas estrictas en 6 consultas (antes aceptaban casi cualquier resultado) según los datos reales de la base; periodo esperado en las consultas con «este mes» y «en lo que va del año» | `data/eval/eval_dataset.jsonl` | Evitar aciertos inflados |
| Defecto corregido: el script de PowerShell llamaba a la evaluación con un nombre que no existía (fallaba al ejecutarse); ahora también copia la referencia y hace una pausa entre consultas por la cuota gratuita | `scripts/run-chatbot-eval.ps1` | Que la evaluación con la IA real se pueda ejecutar |
| La verificación del dataset usa la referencia independiente | `scripts/verificar_dataset.py` | Comprobar la base de pruebas antes de evaluar |

### PR #14 · Resultados extensos: vista previa, «Ver todo» y descarga en CSV
- **Rama:** `feature/resultados-extensos` · **Versión del módulo:** 18.0.1.12.0
- **Estado:** fusionado el 2026-11-16, con las pruebas de GitHub Actions en verde.
- **Origen:** recomendación de la tutora. Antes, el chat cortaba las facturas en 10 y los pedidos en
  15 sin dar forma de ver el resto, y el listado de ventas de un producto mostraba todas las líneas
  en un solo mensaje (38 líneas para FIL-M01).
- **Pruebas:** 136 pruebas en Odoo 18 (21 nuevas, 4 de ellas con descargas reales por HTTP),
  pruebas unitarias, verificación del dataset (31 de 31) y dos pruebas de extremo a extremo con
  Chromium: Ajustes (52 comprobaciones) y resultados extensos sobre la base sintética
  (9 escenarios, 23 comprobaciones). Verificada la actualización desde 18.0.1.11.0.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| El chat muestra un resumen (cantidad, total y saldo) y solo las 5 filas más recientes, con el aviso «Mostrando 5 de N» | `services/result_set.py`, `services/handlers/factura.py`, `ventas.py`, `stock_facturacion.py` | Evitar mensajes muy extensos (recomendación de la tutora) |
| Enlace «Ver todo (N)» que abre la lista nativa de Odoo con los registros exactos de la respuesta | `models/chatbot_query_log.py` (`action_open_result`), `data/chatbot_result_actions.xml`, `models/chatbot_discuss_service.py` | Ver el resultado completo, ordenarlo, filtrarlo y abrir cada documento sin salir de Odoo |
| Enlace «Descargar CSV» cuando el resultado pasa de 5 filas; el archivo se genera en el momento y solo con los campos autorizados (Tabla 6) | `controllers/main.py`, `services/result_set.py` (`EXPORT_COLUMNS`, `build_csv`) | Llevar resultados extensos a Excel sin exponer campos fuera del alcance |
| «Ver todo» y el CSV vuelven a leer los registros con el usuario que los pide: solo el dueño de la consulta los abre y solo ve lo que Odoo le permite | `models/chatbot_query_log.py` (`_result_records`) | Mantener el mínimo privilegio también fuera del chat |
| Auditoría: modelo, registros y cantidad del resultado, veces que se abrió «Ver todo», descargas CSV y fecha de la última; filtros «Resultado extenso» y «Con descarga CSV» | `models/chatbot_query_log.py`, `models/orchestrator.py`, `views/chatbot_query_log_views.xml` | Trazabilidad de los datos que salen del ERP y métricas de uso para el Capítulo 5 |
| Defecto encontrado y corregido: «Ver todo» fallaba para un usuario normal porque Odoo exigía permiso de escritura sobre la auditoría | `data/chatbot_result_actions.xml` (acción con grupo «Usuario interno») | Que el enlace funcione para cualquier usuario, no solo para el administrador |
| Defecto encontrado y corregido: actualizar el módulo fallaba por clave duplicada si el administrador borraba y volvía a crear una fila de permisos, un modelo del catálogo o un parámetro por defecto (mismo tipo de error que el del PR #13) | `data/default_params.xml`, `data/chatbot_intent_permission_data.xml`, `data/chatbot_llm_model_data.xml` (`forcecreate="0"`) | Que la actualización no recree datos que el administrador ya gestionó |
| Las pruebas de Odoo en GitHub Actions se ejecutan con el servidor HTTP activo | `.github/workflows/pruebas.yml` | Probar la descarga del CSV como lo hace el navegador |
| Pruebas nuevas y escenario e2e con la base sintética y una IA simulada | `tests/test_long_results.py`, `tests/test_upgrade_data.py`, `scripts/e2e/resultados_extensos.e2e.js`, `scripts/e2e/fake_llm/` | Evitar regresiones |

### PR #13 · Modelo de respaldo
- **Rama:** `feature/modelo-respaldo` · **Versión del módulo:** 18.0.1.11.0
- **Estado:** fusionado el 2026-11-12, con las pruebas de GitHub Actions en verde.
- **Pruebas:** 115 pruebas en Odoo 18 (23 nuevas), pruebas unitarias y prueba de extremo a extremo
  con Chromium (11 escenarios, 52 comprobaciones); verificada la actualización desde 18.0.1.10.7.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Sección «Modelo de respaldo» en Ajustes con la misma información que el principal (proveedor, API Key, catálogo, actualizar, probar, precios, verificación y uso) | `models/res_config_settings.py`, `views/res_config_settings_views.xml`, `static/src/settings/settings_form_controller_patch.js` | Pedido de la tutora: que el asistente siga respondiendo si el modelo principal falla |
| Si el principal no está disponible responde el respaldo; una respuesta defectuosa no lo activa; sin reintentos que alarguen la espera | `services/llm_client.py` (`complete_json`, `get_fallback_config`, `FALLBACK_CODES`) | Tolerancia a fallos de un servicio externo que el sistema no controla |
| Al guardar basta con que responda uno de los dos; los errores de configuración siempre impiden guardar | `models/res_config_settings.py` (`_chatbot_check_connections`) | Que una caída pasajera no impida configurar, sin aceptar configuraciones que nunca funcionarían |
| Auditoría: «Respondió el respaldo» y «Fallo del modelo principal», filtro y agrupación en Métricas | `models/chatbot_query_log.py`, `models/orchestrator.py`, `views/chatbot_query_log_views.xml` | Medir la disponibilidad con y sin respaldo (Capítulo 5) |
| La tarea semanal actualiza también el catálogo del respaldo | `models/chatbot_llm_model.py` | Mantener al día los modelos de los dos proveedores |
| Migración que re-enlaza parámetros por defecto borrados por versiones anteriores | `migrations/18.0.1.11.0/pre-migrate.py` | Defecto verificado: la actualización fallaba por clave duplicada |
| Pruebas del respaldo y escenarios nuevos de extremo a extremo | `tests/test_fallback.py`, `scripts/e2e/` | Evitar regresiones |

### PR #12 · Probar conexión sin aplicar la configuración
- **Rama:** `fix/probar-conexion-sin-guardar` · **Versión del módulo:** 18.0.1.10.7
- **Estado:** fusionado el 2026-11-12, con las pruebas de GitHub Actions en verde.
- **Pruebas:** 92 pruebas en Odoo 18 (4 nuevas), pruebas unitarias y una prueba de extremo a extremo
  con Chromium (7 escenarios, 32 comprobaciones; en `main` fallaban 9).

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| "Probar conexión" y "Actualizar modelos" ya no guardan proveedor, API key ni modelo | `models/res_config_settings.py` | Que el chat cambie solo al pulsar Guardar; antes, probar una clave de Groq reemplazaba la de Gemini aunque se descartaran los cambios |
| El formulario guarda solo el registro temporal, evita la recarga completa y vuelve a leer ese registro | `static/src/settings/settings_form_controller_patch.js` | Que Ajustes no vuelva a Gemini y muestre la verificación y el catálogo actualizado |
| Al abrir Ajustes se muestra la configuración guardada; solo al cambiar a otro proveedor se propone el recomendado | `models/res_config_settings.py` (`_onchange_chatbot_provider`) | Defecto presente desde el paso 4: Ajustes mostraba siempre el modelo recomendado, y guardar otro dato reemplazaba el modelo guardado |
| La prueba de conexión usa el modelo elegido en el desplegable | `models/res_config_settings.py` (`_chatbot_runtime_config`) | Probar exactamente el modelo que se va a guardar |
| Prueba de extremo a extremo de Ajustes con un proveedor simulado | `scripts/e2e/` | Comprobar en el navegador los flujos que tuvieron defectos |

### PR #10 · Regresiones de Ajustes del chatbot
- **Rama:** `fix/ajustes-chatbot-regresiones` · **Versión del módulo:** 18.0.1.10.6
- **Estado:** fusionado el 2026-11-12, con las pruebas de GitHub Actions en verde.
- **Contexto:** el 11/11 se subieron 5 commits directo a `main`, sin PR (versiones 18.0.1.10.1 a
  18.0.1.10.5): probar conexión y actualizar modelos sin guardar, gratuidad estimada en el catálogo,
  detección de claves de otro proveedor, API key vacía al cambiar de proveedor y User-Agent propio
  para Groq. Dejaron GitHub Actions en rojo.
- **Pruebas:** 88 pruebas en Odoo 18 (2 nuevas) y pruebas unitarias; verificada la actualización
  desde 18.0.1.10.0.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Se conserva la API key guardada cuando el campo llega vacío y el proveedor no cambió | `models/res_config_settings.py` (`set_values`) | Defecto verificado: al cambiar de proveedor y volver al original sin pegar la clave, al Guardar se borraba y el chat dejaba de funcionar |
| La revisión del formato de la clave (`gsk_` / `AIza`) solo se hace si cambian el proveedor, la clave o el modelo | `models/res_config_settings.py` (`_chatbot_check_before_save`) | Defecto verificado: impedía desactivar el asistente o guardar otros datos |
| Código de error `forbidden_network` en la auditoría | `models/chatbot_query_log.py` | Que el bloqueo 403 de Cloudflare no se registre como "Otro" |
| Pruebas ajustadas al nuevo manejo del 403 y a claves de Groq con formato `gsk_`; 2 pruebas nuevas | `scripts/test_chatbot_unit.py`, `tests/test_model_selection.py` | Volver a poner `main` en verde y evitar que los defectos regresen |

**Decisión:** "Probar conexión" y "Actualizar modelos" ya no guardan la configuración (PR #12).

### PR #9 · Facturas ancla del generador y verificación del dataset
- **Rama:** `fix/datos-prueba-factura-ancla` · **Versión de `chatbot_test_data`:** 18.0.1.0.1
- **Estado:** fusionado el 2026-10-20, con las pruebas de GitHub Actions en verde.
- **Pruebas:** base de prueba generada desde cero antes y después del cambio; las 31 consultas
  "execute" del dataset cumplen con los datos reales (antes fallaba Q002).

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Verificación del volumen de pedidos: 1.083 pedidos (900 confirmados, 144 cotizaciones, 39 cancelados) y 656 facturas | Base generada con `chatbot_test_data` | Confirmar que la cifra de la Tabla 5 (~1.000) es correcta; no se cambia el generador |
| Las facturas ancla INV/2026/00001 ($1.250) e INV/2026/00002 ($840) se crean sin impuestos | `chatbot_test_data/models/generator.py` | Defecto verificado: la INV/2026/00001 quedaba en $1.437,50 y "parcialmente pagada", y fallaba Q002 del dataset |
| Script que contrasta el dataset con los datos reales sin llamar a la IA | `scripts/verificar_dataset.py` | Asegurar que las respuestas esperadas del dataset son correctas antes de evaluar a la IA (Capítulo 5) |

### PR #8 · Paso 6: memoria de la sesión y estado del pedido
- **Rama:** `fix/memoria-y-estado-pedido` · **Versión del módulo:** 18.0.1.10.0
- **Estado:** fusionado el 2026-10-19, con las pruebas de GitHub Actions en verde.
- **Pruebas:** 85 pruebas en Odoo 18 (7 nuevas) y 2 pruebas unitarias nuevas. Los tres defectos se
  reprodujeron con el orquestador antes de corregirlos.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Un seguimiento solo hereda el sujeto que le falta (cliente, producto o factura); fechas, ubicación y estado no se arrastran | `services/validator.py` (`enrich_entities_from_session`) | Defecto verificado: tras "stock y facturación del TST-001 en julio", "¿y las ventas de este producto?" filtraba por julio y respondía que no había ventas |
| Al cambiar de tema con una aclaración pendiente, la pregunta nueva empieza limpia; la aclaración conserva lo ya dicho | `models/orchestrator.py` (`_apply_session_memory`) | Defecto verificado: las fechas de la pregunta abandonada pasaban al siguiente seguimiento |
| Una consulta sin resultados ya no queda pendiente | `models/orchestrator.py` | Defecto verificado: la siguiente pregunta se mezclaba con ella |
| Lógica de memoria unificada: una lectura de la sesión y una sola revalidación | `models/orchestrator.py` | Código más simple de explicar y mantener |
| Entidad `order_state` (cotización, pedido, cancelado) con sinónimos; sin estado, pedidos confirmados | `services/prompt_builder.py`, `services/validator.py`, `services/handlers/ventas.py`, `services/help_text.py` | Cumplir las Tablas 14 y 15 de la tesis |
| Pruebas de memoria y de consultas por estado | `tests/test_memory_and_state.py`, `tests/common.py`, `scripts/test_chatbot_unit.py` | Evitar regresiones |

### PR #7 · Paso 5: conversación libre redactada por la IA
- **Rama:** `feature/conversacion-libre` · **Versión del módulo:** 18.0.1.9.0
- **Estado:** fusionado el 2026-10-19, con las pruebas de GitHub Actions en verde.
- **Pruebas:** 78 pruebas en Odoo 18 (9 nuevas) y 3 pruebas unitarias nuevas; verificada la
  actualización desde 18.0.1.8.0.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Intención `conversacion` y campo `reply`: la IA responde saludos, agradecimientos y "¿qué puedes hacer?" en la misma llamada | `services/prompt_builder.py` (prompt, ejemplos y `RESPONSE_SCHEMA`), `models/orchestrator.py` | Que el asistente converse con sus palabras sin textos fijos en el código (pedido para la tesis: "que la IA piense por sí sola") |
| Respuestas fuera de alcance redactadas por la IA, con el mensaje fijo como respaldo | `models/orchestrator.py` | Explicar por qué no puede hacerlo y qué sí puede hacer |
| Reglas: una pregunta de datos va siempre por una consulta, nunca por `conversacion`; `reply` sin cifras | `services/prompt_builder.py` | Mantener el enfoque de la tesis: los datos solo salen de Odoo |
| Control anti-invención: respuesta redactada con cifras, montos o porcentajes se descarta y se registra; límite de 400 caracteres | `services/validator.py` (`clean_reply`), `models/chatbot_query_log.py` | Garantizar que la IA nunca entregue datos inventados y medir cuántas veces lo intenta |
| La conversación no consulta Odoo ni borra la consulta pendiente | `models/orchestrator.py` | Que un "gracias" en medio de una aclaración no pierda la consulta |
| 6 consultas de conversación en el dataset y comportamientos `converse` / `not_conversation` en el evaluador | `data/eval/eval_dataset.jsonl`, `scripts/chatbot_eval_runner.py` | Evaluar la nueva ruta en el Capítulo 5 |
| Pruebas de saludo, agradecimiento, capacidades, rechazo redactado, cifras descartadas y datos disfrazados de charla | `tests/test_conversation.py`, `scripts/test_chatbot_unit.py` | Evitar regresiones |

### PR #6 · Paso 4: catálogo y validación del modelo de IA
- **Rama:** `feature/seleccion-modelo` · **Versión del módulo:** 18.0.1.8.0
- **Estado:** fusionado el 2026-10-19, con las pruebas de GitHub Actions en verde.
- **Pruebas:** 69 pruebas en Odoo 18 (11 nuevas) y 2 pruebas unitarias nuevas; verificada la
  actualización desde 18.0.1.7.0.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Al cambiar de proveedor, el modelo pasa siempre al recomendado | `models/res_config_settings.py` (`_onchange_chatbot_provider`) | Corregir el defecto verificado: con `openai/gpt-oss-120b` o `qwen/qwen3-32b` el campo se quedaba con un modelo de Groq aunque el proveedor fuera Gemini |
| Catálogo de modelos por proveedor con "Actualizar modelos": sincroniza sin borrar (agrega, actualiza, marca "no disponible", reactiva); tarea semanal | `models/chatbot_llm_model.py`, `data/chatbot_llm_model_data.xml`, `views/chatbot_llm_model_views.xml`, `views/menus.xml`, `security/ir.model.access.csv` | Responder a la tutora de dónde sale la lista de modelos y mantenerla al día sin perder historial |
| Listados solo con modelos de texto (Groq sin audio ni moderación) y todas las páginas de Gemini | `services/llm_client.py` (`list_gemini_models`, `list_groq_models`, `is_text_model`) | Que no se pueda elegir un modelo que no sirve para el chatbot |
| Desplegable filtrado por proveedor, aviso de modelo no disponible, fecha de actualización y enlace a precios | `models/res_config_settings.py`, `views/res_config_settings_views.xml` | Evitar elegir un modelo de otro proveedor y dejar claro que la API no informa si es gratuito |
| Prueba de conexión al guardar si cambió el proveedor, la API key o el modelo; no al desactivar ni al cambiar otros datos; rechazo de modelos de otro proveedor | `models/res_config_settings.py` (`set_values`, `_chatbot_check_before_save`) | Que no se guarde una configuración que no funciona y que una caída del proveedor no impida apagar el asistente |
| Estado del proveedor en Ajustes: última verificación y última falla de la auditoría | `models/res_config_settings.py`, `views/res_config_settings_views.xml` | Ver de un vistazo si la IA está fallando después de guardar |
| Corrección de "Activar asistente": se guarda siempre como "True" / "False" | `models/res_config_settings.py` | Defecto verificado en `main`: Odoo borra el parámetro de un booleano en False, el asistente seguía activo y el ajuste volvía a aparecer marcado |
| Pruebas de cambio de proveedor, catálogo, desplegable, guardado y estado; paginación de Gemini y filtro de Groq | `tests/test_model_selection.py`, `scripts/test_chatbot_unit.py` | Evitar regresiones en la configuración del LLM |

### PR #5 · Paso 3: velocidad de la llamada a la IA
- **Rama:** `feature/velocidad-llm` · **Versión del módulo:** 18.0.1.7.0
- **Estado:** fusionado el 2026-10-19, con las pruebas de GitHub Actions en verde.
- **Pruebas:** 58 pruebas en Odoo 18 (5 nuevas) y 3 pruebas unitarias nuevas; verificada la
  actualización desde 18.0.1.6.0 (timeout de 45 s a 20 s).

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Gemini 2.5 Flash y Flash-Lite sin "pensamiento" (`thinkingBudget: 0`); 2.5 Pro y otros modelos conservan la configuración del proveedor | `services/llm_client.py` (`_gemini_generation_config`) | Responder más rápido: clasificar y extraer datos no requiere razonar |
| Esquema de respuesta (`responseSchema`) generado desde las intenciones, entidades y estados permitidos | `services/prompt_builder.py` (`RESPONSE_SCHEMA`, `ENTITY_KEYS`), `services/validator.py`, `models/orchestrator.py` | Evitar JSON inválido e intenciones inventadas; una sola lista de entidades |
| Timeout por defecto de 20 s y un solo reintento; migración que cambia el valor antiguo de 45 s y respeta uno personalizado | `services/llm_client.py`, `models/res_config_settings.py`, `data/default_params.xml`, `hooks.py`, `migrations/18.0.1.7.0/post-migrate.py` | Bajar el peor caso de espera de más de 2 minutos a unos 41 s |
| Ejemplo "Hola" en el prompt y pruebas de que el chat siempre responde, también con la IA caída | `services/prompt_builder.py`, `tests/test_speed.py` | Que un saludo nunca quede sin respuesta |
| Pruebas de la configuración enviada a Gemini, del esquema y de los reintentos | `scripts/test_chatbot_unit.py`, `tests/test_speed.py` | Evitar regresiones en la llamada a la IA |

### PR #4 · Paso 2: permisos por consulta
- **Rama:** `feature/permisos-por-consulta` · **Versión del módulo:** 18.0.1.6.0
- **Estado:** fusionado el 2026-10-19, con las pruebas de GitHub Actions en verde.
- **Pruebas:** 53 pruebas en Odoo 18 (13 nuevas, por perfil de usuario); verificada la
  actualización desde 18.0.1.5.0.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Tabla editable de permisos por consulta con los grupos mínimos (Facturación, Inventario / Usuario, Ventas / Usuario) | `models/chatbot_intent_permission.py`, `data/chatbot_intent_permission_data.xml`, `views/chatbot_intent_permission_views.xml`, `views/menus.xml`, `security/ir.model.access.csv` | Aplicar el principio de mínimo privilegio: cada consulta exige el rol de su módulo, porque Odoo permite lecturas cruzadas (por ejemplo, todo usuario interno lee existencias) |
| Control de permisos en el orquestador, antes de ejecutar y antes de pedir datos faltantes; registro como "Sin permiso" con código propio | `models/orchestrator.py`, `models/chatbot_query_log.py` | Que un usuario sin el rol no reciba datos ni preguntas de aclaración, y que el intento quede auditado |
| Mensajes que no confirman registros no visibles ("…entre las facturas que puedes consultar") y aviso de totales parciales | `services/handlers/access.py`, `services/handlers/factura.py`, `services/handlers/ventas.py`, `services/handlers/stock_facturacion.py` | Que el usuario entienda que la respuesta se limita a lo que puede ver (por ejemplo, un vendedor que solo ve sus pedidos) |
| `/help` muestra solo las consultas permitidas | `services/help_text.py`, `models/discuss_channel.py` | No ofrecer ejemplos de consultas que el usuario no puede hacer |
| Pruebas por perfil: sin grupos, solo Inventario, administrador de Inventario, solo Facturación, vendedor, administrador; edición de la tabla y su seguridad | `tests/test_permissions.py`, `tests/test_metrics.py` | Demostrar la matriz de permisos para la tesis y evitar regresiones |

### PR #3 · Paso 1: métricas y monitoreo
- **Rama:** `feature/metricas-y-monitoreo` · **Versión del módulo:** 18.0.1.5.0
- **Estado:** fusionado el 2026-10-19, con las pruebas de GitHub Actions en verde.
- **Pruebas:** 40 pruebas en Odoo 18 (14 nuevas) y pruebas unitarias; verificados el camino real de
  las reacciones de Discuss y la actualización desde 18.0.1.4.1.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Resultado clasificado de cada mensaje (respondida, sin resultados, aclaración, rechazada, sin permiso, IA no disponible, IA respondió mal, error interno) y código de error de la IA | `models/chatbot_query_log.py`, `models/orchestrator.py` | Saber cuándo el chatbot responde bien, cuándo no y cuándo la IA no está disponible (observación de la tutora) |
| Tiempos por etapa (IA, Odoo, total) y número de reintentos | `models/orchestrator.py`, `services/llm_client.py` | Saber dónde se demora la respuesta; medición de "antes" para el paso 3 |
| Proveedor, modelo y tokens de entrada, salida y razonamiento | `services/llm_client.py` (`complete_json(meta=…)`, `_gemini_usage`, `_groq_usage`) | Comparar modelos y medir el costo del "pensamiento" de Gemini |
| Valoración 👍 / 👎 con reacciones de Discuss | `models/mail_message_reaction.py`, `models/chatbot_discuss_service.py` | Medir si la respuesta le sirvió al usuario en uso real |
| Menú *Chatbot → Métricas* (gráfico, tabla dinámica, filtros, agrupaciones) y Auditoría ampliada | `views/chatbot_query_log_views.xml`, `views/menus.xml` | Analizar resultados y latencias sin herramientas externas; exportar datos para el Capítulo 5 |
| Ajuste "Conservar auditoría (días)" y tarea diaria de limpieza | `models/res_config_settings.py`, `views/res_config_settings_views.xml`, `data/ir_cron.xml`, `data/default_params.xml` | Limitar cuánto tiempo se guardan las preguntas de los usuarios (privacidad) |
| Error de permisos de Odoo mostrado en español; detalle técnico solo en el log | `models/orchestrator.py` (`FORBIDDEN_MSG`) | Que el usuario no vea mensajes técnicos en inglés |
| Pruebas de métricas | `tests/test_metrics.py`, `scripts/test_chatbot_unit.py` | Comprobar cada clasificación, tiempos, metadatos, reacciones y limpieza |

### PR #2 · Plan de mejoras y pendientes de la tesis (solo documentación)
- **Rama:** `docs/plan-mejoras-llm-y-permisos`
- **Estado:** fusionado el 2026-10-19, con las pruebas de GitHub Actions en verde.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| Plan de avance en 9 pasos y puntos 7 a 14 (velocidad, conversación, modelo, redacción, permisos, métricas, ruta híbrida, límites) | `docs/SEGUIMIENTO_CAMBIOS.md` | Ordenar el trabajo en pasos pequeños, cada uno probado antes del siguiente |
| Cambios del documento derivados de cada punto, declaración del uso de IA (formato UTPL) y defensa ante el tribunal | `docs/PENDIENTES_TESIS.md` | Mantener la tesis alineada con el código y preparar la defensa |

### PR #1 · Correcciones, CU-05 y pruebas automáticas (fusionado el 2026-10-13)
- **Ramas:** `claude/repository-analysis-84h0jn`, `feature/cu05-stock-facturacion-producto` y
  `fix/correcciones-handlers-y-pruebas-odoo` · **Versión del módulo:** 18.0.1.4.1
- **Pruebas:** 26 pruebas en Odoo 18, en verde en GitHub Actions.

| Qué se hizo | Dónde | Para qué |
|---|---|---|
| El resumen de ventas por cliente cuenta y suma todos los pedidos, no solo los 15 más recientes | `services/handlers/ventas.py` | Que los totales de ventas sean correctos |
| Reglas de registro: cada usuario ve solo sus sesiones, mensajes y consultas; el administrador ve todo | `security/chatbot_security.xml` | Privacidad entre usuarios |
| CU-05: stock y facturación por producto en un periodo | `services/handlers/stock_facturacion.py`, `services/prompt_builder.py`, `services/validator.py`, `models/orchestrator.py` | Responder en una sola consulta existencias y lo facturado (caso de uso de la tesis) |
| Fecha actual enviada a la IA y fechas normalizadas a AAAA-MM-DD | `services/prompt_builder.py`, `services/validator.py` | Resolver "este mes" o "julio" y evitar errores por fechas inválidas |
| Stock unificado: existencia, reservado y disponible, con el mismo cálculo con o sin ubicación | `services/handlers/stock.py` | Que CU-02 y CU-05 den cifras coherentes con Odoo |
| CU-01 aplica el periodo de fechas | `services/handlers/factura.py` | Cumplir lo que dice la Tabla 15 de la tesis |
| El chat no muestra textos de errores internos | `models/chatbot_discuss_service.py` | No exponer detalles técnicos al usuario |
| API key de Gemini en el encabezado y timeout de 45 s en Ajustes | `services/llm_client.py`, `models/res_config_settings.py` | Seguridad de la clave y configuración coherente |
| 26 pruebas en Odoo, script local y GitHub Actions | `tests/`, `scripts/run-odoo-tests.ps1`, `.github/workflows/pruebas.yml` | Detectar errores automáticamente en cada cambio |
| Test de errores HTTP corregido y 5 consultas de CU-05 en el dataset | `scripts/test_chatbot_unit.py`, `data/eval/eval_dataset.jsonl` | Pruebas en verde y evaluación del nuevo caso de uso |
| Listas de seguimiento del código y de la tesis | `docs/SEGUIMIENTO_CAMBIOS.md`, `docs/PENDIENTES_TESIS.md` | Llevar el control de lo hecho y lo pendiente |

---

## Plan de avance (paso a paso)

Cada paso va en **su propia rama**, con pruebas automáticas, un PR hacia `main` y una **prueba
manual en tu Odoo con Gemini real** antes de pasar al siguiente. Si algo falla en la prueba manual,
se corrige en esa misma rama.

| Paso | Punto | Rama sugerida | Por qué en este orden |
|---|---|---|---|
| 1 ✅ | 12. Métricas y monitoreo | `feature/metricas-y-monitoreo` | Medir primero: da los números de "antes" para todo lo demás |
| 2 ✅ | 11. Permisos por consulta | `feature/permisos-por-consulta` | Seguridad; la Ruta 2 (paso 7) depende de esta tabla |
| 3 ✅ | 7. Velocidad de la IA | `feature/velocidad-llm` | Con las métricas ya activas se mide el antes y el después |
| 4 ✅ | 9. Selección y validación del modelo | `feature/seleccion-modelo` | Corrige el defecto del campo "Modelo" y valida la configuración |
| 5 ✅ | 8. Conversación libre | `feature/conversacion-libre` | Requiere la IA rápida (paso 3), porque los saludos también la llaman |
| 6 ✅ | 3 y 4. Memoria y `order_state` | `fix/memoria-y-estado-pedido` | Ajustes acotados sobre el flujo actual |
| 7 | 13. Ruta híbrida | `feature/ruta-hibrida` | Usa la tabla de permisos (paso 2), las métricas (paso 1) y la clasificación (paso 5) |
| 8 | 6. Dataset de evaluación | `feature/dataset-evaluacion` | Con todas las rutas listas, se amplía y se ejecuta la evaluación final |
| 9 | 5 y 10. Respuesta sin bloqueo y redacción por IA (opcionales) | `feature/respuesta-asincrona` | Mejoras finales si queda tiempo |

**Ciclo de cada paso**
1. Crear la rama desde `main` actualizado.
2. Implementar con pruebas automáticas (unitarias y en Odoo).
3. Abrir el PR, con la lista de comprobación para la prueba manual en tu Odoo con Gemini real.
4. Cuando GitHub Actions pase, fusionar el PR en `main`.
5. Agregar la entrada en **Registro de cambios aprobados** (qué, dónde, para qué) y marcar las
   casillas del punto.
6. Empezar el paso siguiente. Si la prueba manual encuentra algo, se corrige en el paso siguiente
   o en una rama `fix/…`.

---

## Hecho

### Revisión inicial
- [x] Test de mapeo de errores HTTP que fallaba (`scripts/test_chatbot_unit.py`).
- [x] Resumen de ventas por cliente: contaba y sumaba solo los 15 pedidos más recientes; ahora usa
      todos y el límite de 15 aplica solo al listado.
- [x] Reglas de registro: cada usuario ve solo sus sesiones, mensajes y consultas; el administrador
      del chatbot ve todo.
- [x] Comentarios del orquestador en español uniforme.

### CU-05: stock y facturación por producto
- [x] Nueva intención `consultar_stock_facturacion_producto` con su handler
      (`services/handlers/stock_facturacion.py`).
- [x] Prompt con reglas y ejemplos de CU-05; se envía la fecha actual al LLM para resolver "este mes",
      "julio", etc.
- [x] Validador: entidad requerida para CU-05 y normalización de fechas a AAAA-MM-DD (las no válidas
      se descartan).
- [x] Los datos faltantes se piden con "o" ("el nombre del producto o el código del producto").
- [x] 5 consultas de CU-05 en el dataset (Q052 a Q056) y corrección del ID duplicado Q050 → Q051.
- [x] Ayuda (`/help`), mensaje de bienvenida y documentación actualizados.

### Stock unificado (CU-02 y CU-05)
- [x] Ambos casos calculan desde `stock.quant` y muestran existencia, reservado y disponible para la
      venta. Verificado contra `qty_available` y `free_qty` de Odoo.

### Punto 1: correcciones rápidas
- [x] El chat ya no muestra el texto de errores internos; muestra el mensaje amable.
- [x] CU-01 aplica el periodo (`date_from`, `date_to`) sobre la fecha de factura.
- [x] Timeout por defecto coherente: 45 s también en Ajustes.
- [x] La API key de Gemini se envía en el encabezado `x-goog-api-key`, no en la URL.
- [x] Ventas con fecha final: **no era un error**. Odoo 18 ya incluye todo el día al comparar una
      fecha y hora con `<= AAAA-MM-DD`. Se dejó una prueba que protege ese comportamiento.

### Punto 2: pruebas automáticas
- [x] 26 pruebas dentro de Odoo (`addons/custom/chatbot_assistant/tests/`), con datos propios:
  - [x] CU-01 a CU-05, ambigüedad, ubicación inexistente y facturas en borrador.
  - [x] Flujo completo del orquestador con el LLM simulado (sin red): datos faltantes, seguimiento,
        fuera de alcance, intención inventada y envío de la fecha actual.
  - [x] Privacidad: un usuario no ve sesiones, mensajes ni consultas de otro; el administrador sí.
  - [x] Errores internos no visibles en el chat de Discuss.
- [x] Se comprobó que las pruebas fallan con el código anterior a las correcciones (filtro por periodo
      y mensaje de error).
- [x] Prueba unitaria (sin Odoo) de que la API key no viaja en la URL.
- [x] Script `scripts/run-odoo-tests.ps1` para correr las pruebas en tu PC.
- [x] GitHub Actions (`.github/workflows/pruebas.yml`): pruebas unitarias y pruebas en Odoo 18 en cada
      push y pull request.

---

## Pendiente

### Punto 3: memoria de conversación
- [x] Evitar que entidades de una pregunta anterior se mezclen cuando el usuario cambia de tema.
      Verificado: un seguimiento arrastraba las fechas de la pregunta anterior, y una aclaración
      abandonada o una consulta sin resultados contaminaban la siguiente pregunta.
- [x] Simplificar la lógica de fusión del orquestador (hoy valida dos veces y lee la sesión dos veces).
- [x] Pruebas de cambio de tema.

### Punto 4: intenciones y entidades del documento
- [x] `intencion_desconocida`: se reemplaza por la intención `conversacion` (punto 8).
- [x] Decidir sobre `order_state` (cotización, pedido, cancelado): implementado.
- [x] Volumen de pedidos del generador: 350 en el código vs. ~1.000 en la tesis. Verificado
      generando la base: `TARGET_SALE_ORDERS = 350` son solo los pedidos sueltos; las 600 facturas
      adicionales crean también sus pedidos. Total: 1.083 pedidos (900 confirmados, 144
      cotizaciones, 39 cancelados) y 656 facturas. La cifra de la tesis es correcta; no se cambia.
- [x] Facturas ancla del generador con impuesto: INV/2026/00001 quedaba en $1.437,50 y
      "parcialmente pagada" en lugar de $1.250 pagada (fallaba Q002 del dataset). Corregido.

### Punto 5: la llamada al LLM no debe bloquear el chat
- [ ] Procesar la respuesta fuera de la transacción del mensaje (cola, cron o `postcommit`), con
      indicador de "escribiendo…" en Discuss. Tu mensaje debe aparecer de inmediato.
- [ ] Revisar reintentos y timeout para que no superen el límite del worker de Odoo (ver punto 7).

### Punto 6: dataset de evaluación
- [ ] Más consultas ambiguas (hoy solo 4).
- [x] Etiquetas más estrictas: se eliminaron `clarify_or_execute`, `clarify_or_not_found`,
      `reject_or_clarify` y se compara con una referencia independiente (PR #15).
- [ ] Más variedad: errores de tipeo, preguntas encadenadas y cambios de tema.
- [ ] Ejecutar `run-chatbot-eval.ps1` con la API key y guardar resultados por modelo.

### Punto 7: velocidad de la llamada a la IA
Va antes del punto 8, porque con el 8 los saludos también llaman a la IA. Conviene hacer primero el
punto 12 (métricas) para medir los tiempos antes y después de estas mejoras.
- [x] Desactivar el "pensamiento" de Gemini 2.5 (`thinkingConfig: {thinkingBudget: 0}`); la tarea es
      clasificar y extraer datos, no razonar.
- [x] Exigir el formato con `responseSchema` (Gemini) y `json_object` (Groq) para evitar JSON inválido.
- [x] Timeout de ~20 s y un solo reintento (hoy 45 s × 3 intentos más pausas: más de 2 minutos).
- [ ] Revisar el caso "Hola" sin respuesta con el registro de Chatbot → Consultas (estado, error,
      latencia). Avance: el código siempre responde (probado con rechazo y con la IA caída) y "Hola"
      está en los ejemplos del prompt. Falta confirmar la causa con Gemini real en la prueba manual.

### Punto 8: conversación libre con datos siempre desde Odoo (arquitectura híbrida)
- [x] Nueva intención `conversacion` y campo `reply` en el JSON: para saludos, agradecimientos,
      "¿qué puedes hacer?" y charla, la IA redacta la respuesta en la misma llamada (sin textos fijos
      en el código y sin llamada extra).
- [x] Respuestas fuera de alcance redactadas por la IA (por qué no puede y qué sí puede hacer), con el
      mensaje fijo actual solo como respaldo si `reply` viene vacío.
- [x] Regla en el prompt: si la pregunta es sobre datos de la empresa, se usa una intención de
      consulta, nunca `conversacion`.
- [x] Control anti-invención en el validador: si una respuesta conversacional contiene montos,
      números de factura o códigos de producto, se descarta y no se muestra.
- [x] Límite de longitud de `reply`.
- [x] Pruebas: saludo, agradecimiento, pregunta de capacidades, rechazo redactado y pregunta de datos
      disfrazada de charla ("¿cuánto vendí ayer?").
- [x] Consultas de conversación en el dataset de evaluación.

### Punto 9: selección y validación del modelo

**Defecto verificado en Odoo 18:** al cambiar de Groq a Gemini, el campo "Modelo" solo se corrige si
el nombre contiene "llama" o "groq". Con `openai/gpt-oss-120b` o `qwen/qwen3-32b` el campo se queda
con el modelo de Groq aunque el proveedor sea Gemini, y el chat falla con "modelo no encontrado".
(La lista de "Listar modelos" sí es correcta: con Gemini solo consulta a Google y con Groq solo a
Groq; los modelos Gemma que aparecen con Gemini son de Google.)

**Arreglo inmediato**
- [x] Al cambiar de proveedor, reemplazar **siempre** el modelo por el recomendado del nuevo proveedor
      (Gemini → `gemini-2.5-flash`; Groq → `llama-3.3-70b-versatile`), sin adivinar por el nombre.

**Catálogo de modelos en Odoo**
- [x] Tabla de modelos por proveedor (proveedor, ID, nombre, descripción, límite de tokens,
      disponible) y botón **"Actualizar modelos"**.
- [x] La actualización **sincroniza, no borra**, y solo toca el proveedor consultado:
  - modelo nuevo → se agrega;
  - modelo existente → se actualizan sus datos;
  - modelo que ya no aparece → se marca **"No disponible"** y sale del desplegable;
  - modelo que vuelve a aparecer → se marca disponible otra vez.
- [x] Guardar la fecha de la última actualización y mostrarla en Ajustes.
- [x] (Opcional) Tarea programada que actualice el catálogo una vez por semana.
- [x] El campo "Modelo" pasa a ser un **desplegable filtrado por el proveedor elegido**, solo con
      modelos de texto disponibles y el recomendado marcado; así no se puede elegir un modelo de otro
      proveedor.
- [x] Filtrar también la lista de Groq: hoy muestra todo su catálogo, incluidos modelos que no son
      de texto (por ejemplo, Whisper para audio).
- [x] Leer todas las páginas del listado de Gemini (hoy pide hasta 100 y no sigue `nextPageToken`).
- [x] Mostrar los datos que entrega la API (nombre, descripción, límite de tokens) y un enlace a la
      página de precios del proveedor, ya que la API no informa si un modelo es gratuito.
- [x] Aviso en Ajustes si el modelo configurado quedó **"No disponible"**: "El modelo configurado ya
      no está disponible en <proveedor>. Elige otro."

**Validación al guardar la configuración**
- [x] Al pulsar **Guardar**, si cambió el proveedor, la API key o el modelo, probar la conexión
      automáticamente:
  - si funciona, guardar y mostrar "Conexión verificada el <fecha> con <modelo>";
  - si falla, no guardar y explicar el motivo (API key inválida, modelo inexistente en el proveedor,
    sin conexión, cuota agotada).
- [x] No probar cuando solo cambian otros datos (temperatura, timeout) ni al **desactivar** el
      chatbot, para que una caída del proveedor no impida apagar el asistente.
- [x] Validar también que el modelo pertenezca al proveedor elegido ("El modelo 'qwen/qwen3-32b' no
      pertenece a Google Gemini").
- [x] Mantener el botón **"Probar conexión"** para verificar en cualquier momento sin guardar.

**Fallos después de guardar (fuera del control del sistema)**
- [x] Indicador en Ajustes con el último error del proveedor y su fecha.
- [x] (Opcional) **Modelo de respaldo**: si el principal falla (caída, cuota agotada), intentar con
      otro configurado, incluso de otro proveedor, y registrar en el log qué modelo respondió.

**Pruebas**
- [x] Cambio Groq → Gemini con `llama-3.3-70b-versatile`, `openai/gpt-oss-120b`, `qwen/qwen3-32b` y
      `deepseek-r1-distill-llama-70b`: el campo debe quedar en `gemini-2.5-flash`. Y el cambio
      inverso Gemini → Groq.
- [x] Sincronización del catálogo: agregar, actualizar, marcar "No disponible" y reactivar.
- [x] El desplegable solo muestra modelos disponibles del proveedor elegido.
- [x] Guardar con conexión fallida no guarda y muestra el motivo; desactivar el chatbot guarda sin
      probar.
- [x] (Si se implementa) el modelo de respaldo responde cuando el principal falla.

**Defecto encontrado y corregido en este paso:** el ajuste "Activar asistente" no se podía apagar.
Odoo borra el parámetro de un booleano guardado en False; el asistente lo leía como activo y el
ajuste volvía a aparecer marcado. Verificado en una base de `main`; ahora se guarda como "True" /
"False" y la desactivación se mantiene al actualizar el módulo.

### Punto 10 (opcional): respuestas de datos redactadas por la IA
- [ ] Interruptor en Ajustes "Respuestas redactadas por la IA", apagado por defecto.
- [ ] Segunda llamada a la IA con los datos del handler para redactar la respuesta.
- [ ] Verificación: cada número de la respuesta debe existir en los datos de Odoo; si no, se usa la
      plantilla.
- [ ] Experimento para el Capítulo 5: plantilla vs. redacción por IA (exactitud, latencia,
      naturalidad).

### Punto 11: usuarios sin permisos (hallazgos verificados en Odoo 18)
La seguridad funciona: el chatbot nunca muestra datos que Odoo no permita ver al usuario. Lo que hay
que mejorar son los mensajes y una decisión de diseño.
- [x] **Mensaje técnico en inglés al usuario** (resuelto en el paso 1 al clasificar "Sin permiso"). Sin permiso de Contabilidad o Ventas, el chat muestra
      el error crudo de Odoo ("You are not allowed to access 'Journal Entry'… groups: Invoicing/
      Administrator"). Debe responder en español y sin detalles técnicos, por ejemplo "No tienes
      permiso para consultar facturas. Pide acceso al administrador.", y registrar el detalle solo
      en el log. Causa: `AccessError` hereda de `UserError` y el orquestador muestra su texto.
- [x] **Registros que existen pero el usuario no puede ver.** Un vendedor que solo ve sus propios
      documentos recibe "No encontré la factura INV/…" o "No hay pedidos confirmados", aunque existan.
      Cambiar a "No encontré… o no tienes acceso a ese registro" (sin confirmar que existe).
- [x] **Totales parciales sin aviso.** En CU-05 el administrador ve 137 unidades facturadas en 29
      facturas y el vendedor ve 0 en 0, porque Odoo filtra las facturas que puede ver. Es correcto
      por seguridad, pero la respuesta debe aclarar "según los documentos a los que tienes acceso"
      cuando el usuario no tiene acceso total.
- [x] **Permiso del módulo de cada consulta (decidido).** Odoo reparte la lectura entre módulos de
      forma cruzada (verificado en los `ir.model.access.csv` de Odoo 18):
      - `stock.quant` y `res.partner`: los lee **cualquier usuario interno**.
      - `sale.order`: también Facturación, Inventario, Fabricación y Proyectos.
      - `account.move`: también Ventas (solo sus documentos), Compras, Punto de Venta y Gastos.

      El asistente exigirá, además de los permisos de Odoo, el grupo del módulo de cada consulta:

      | Consulta | Grupo exigido |
      |---|---|
      | CU-01 Facturas | Facturación o Contabilidad |
      | CU-02 Stock | Inventario (Usuario o Administrador) |
      | CU-03 Ventas | Ventas |
      | CU-04 Vendedor asignado | Ventas |
      | CU-05 Stock + facturación | Inventario **y** Facturación |

  - [x] **Implementación (opción A, decidida): tabla editable** en *Chatbot → Permisos por consulta*, una fila por intención con los grupos exigidos (todos deben
        cumplirse). Se carga con valores por defecto al instalar (`noupdate`) y el administrador del
        chatbot puede cambiarla sin tocar código. Una fila sin grupos usa solo los permisos de Odoo.
  - [x] **Grupos mínimos por defecto** (nivel Usuario; el Administrador de cada módulo incluye al
        Usuario en Odoo 18, así que pasa automáticamente con `has_group`):

        | Consulta | Grupo técnico mínimo | Nombre en Ajustes → Usuarios |
        |---|---|---|
        | CU-01 Facturas | `account.group_account_invoice` | Facturación / Contabilidad: Facturación |
        | CU-02 Stock | `stock.group_stock_user` | Inventario: Usuario |
        | CU-03 Ventas | `sales_team.group_sale_salesman` | Ventas: Usuario, solo documentos propios |
        | CU-04 Vendedor asignado | `sales_team.group_sale_salesman` | Ventas: Usuario, solo documentos propios |
        | CU-05 Stock + facturación | `stock.group_stock_user` y `account.group_account_invoice` | Inventario: Usuario y Facturación |

  - [x] Caso especial: el grupo oculto `account.group_account_readonly` (solo lectura contable) no
        incluye a Facturación; queda fuera por defecto. Como la tabla exige *todos* los grupos de una
        fila, para admitir a esos usuarios habría que quitar Facturación de la fila (pasa a depender
        solo de los permisos de Odoo).
  - [x] **Dónde va el control:** en el orquestador, después del validador y antes de ejecutar el
        handler. Es solo del chatbot: no modifica ningún permiso de Odoo ni afecta otras pantallas.
        Se evalúa por usuario y en cada mensaje, con los grupos que tenga en ese momento.
  - [x] Sin el grupo: no se consulta nada y se responde en español, por ejemplo "No tienes permiso
        para consultar inventario. Pide acceso al administrador."
  - [x] Registrar el intento rechazado en el log con estado `forbidden` ("sin permiso") para
        auditoría.
  - [x] Las reglas de registro de Odoo se siguen aplicando encima (un vendedor ve solo sus documentos).
  - [x] Seguridad de la tabla: el administrador del chatbot la edita; los usuarios solo la leen.
  - [x] (Opcional) `/help` muestra solo los ejemplos de las consultas que el usuario puede hacer.
- [x] Pruebas por perfil y por consulta: usuario interno sin grupos, solo Inventario, vendedor (solo
      sus documentos), usuario de Facturación y administrador; con la opción activada y desactivada.

**Implementado en `feature/permisos-por-consulta` (versión 18.0.1.6.0)**
- Tabla *Chatbot → Permisos por consulta* con los grupos mínimos cargados al instalar; el control
  se aplica antes de ejecutar y antes de pedir datos faltantes.
- Mensajes: "No encontré la factura X entre las facturas que puedes consultar", "No hay pedidos
  confirmados que puedas consultar…" y el aviso "Solo se incluyen los documentos a los que tienes
  acceso" cuando el usuario ve parte de los documentos.
- `/help` muestra solo las consultas permitidas.
- 13 pruebas nuevas por perfil (53 en total); verificada la actualización desde 18.0.1.5.0.

### Punto 12: métricas y monitoreo (observación de la tutora)
Objetivo: saber cuándo el chatbot responde bien, cuándo no, cuándo la IA no está disponible y dónde
se demora. Hoy *Chatbot → Auditoría de consultas* guarda la latencia total, un "éxito" sí/no y el
error como texto libre, lo que no basta para analizar.

**Resultado clasificado de cada mensaje** (lista fija, para filtrar y agrupar)
- [x] Respondida con datos · Sin resultados · Aclaración pedida · Conversación · Rechazada (fuera de
      alcance) · Sin permiso · IA no disponible · IA respondió mal (JSON inválido o intención
      inventada) · Error interno.
- [x] Código de error de la IA como campo propio: timeout, sin conexión, cuota agotada (429), API key
      inválida, modelo inexistente, servicio caído (5xx), respuesta bloqueada.

**Tiempos y datos de la llamada**
- [x] Tiempo de la IA, tiempo de la consulta a Odoo y tiempo total, por separado.
- [x] Número de reintentos.
- [x] Proveedor y modelo que respondieron.
- [x] Tokens usados (entrada y salida), que Gemini y Groq informan en cada respuesta.

**Coherencia de las respuestas**
- [ ] Evaluación controlada con el dataset (`run-chatbot-eval.ps1`): métrica principal del
      Capítulo 5.
- [x] Opinión del usuario en el chat: reacciones 👍 / 👎 en la respuesta del bot (Discuss ya las
      tiene), registradas en el log para revisar las respuestas con 👎.

**Panel de análisis en Odoo** (vistas nativas)
- [x] Gráficos: consultas por día, por resultado, por intención y por modelo.
- [x] Tabla dinámica: latencia promedio y máxima por etapa, intención y modelo; porcentaje de cada
      resultado.
- [x] Filtros listos: "IA no disponible", "Lentas (> 5 s)", "Con 👎", "Sin permiso", "Hoy",
      "Esta semana".
- [x] Exportación a Excel para los gráficos de la tesis (exportación nativa de las vistas de Odoo).

**Disponibilidad y retención**
- [x] Disponibilidad del servicio = consultas sin fallo de la IA / total de consultas (se obtiene agrupando por Resultado en Métricas).
- [ ] (Opcional) Tarea programada que pruebe la conexión periódicamente y registre caídas aunque nadie
      use el chat.
- [x] Opción para borrar registros con más de N días (privacidad).

**Pruebas**
- [x] Cada tipo de resultado queda bien clasificado (con la IA simulada).
- [x] Los tiempos por etapa se registran también cuando hay error (el total incluye ambas etapas).
- [x] Una reacción 👍 / 👎 en el chat queda asociada a su registro del log.
- [x] La limpieza por antigüedad borra solo los registros vencidos.

**Implementado en `feature/metricas-y-monitoreo` (versión 18.0.1.5.0)**
- Menú **Chatbot → Métricas** (gráfico, tabla dinámica, lista) y **Chatbot → Auditoría** con los nuevos
  campos, filtros y agrupaciones.
- Ajuste **"Conservar auditoría (días)"** (0 = conservar todo) y tarea diaria de limpieza.
- 14 pruebas nuevas en Odoo (40 en total) y 2 unitarias; verificado también el camino real de las
  reacciones de Discuss y la actualización desde la versión 18.0.1.4.1.
- Los registros creados antes de esta versión quedan sin "Resultado".

### Punto 13: ruta híbrida, consultas flexibles validadas (propuesta de la tutora)
Las preguntas que coinciden con un caso de uso siguen por la **Ruta 1** (consulta estructurada fija,
como hoy). Las demás preguntas de datos van por una **Ruta 2**: la IA arma un plan de consulta en
JSON a partir de un catálogo autorizado, el sistema lo valida contra una lista blanca y lo ejecuta en
el ORM. Ejemplo: "¿Cuántos productos cuestan menos de 100 dólares?" → `product.product`,
`list_price < 100`, contar. Cubre la pregunta de precios, por lo que no hace falta un CU-06 aparte.

**Catálogo autorizado** (implementa la Tabla 6 de la tesis, que hoy no se aplica en el código)
- [ ] Modelos permitidos: `product.product`, `res.partner`, `sale.order`, `account.move`,
      `stock.quant`.
- [ ] Por cada campo: nombre técnico, descripción en español para la IA, tipo y operadores
      permitidos (por ejemplo, `list_price` = "precio de venta"; distinguirlo del costo).
- [ ] Campos sensibles fuera de la lista (RUC/cédula, costo de compra, etc.).
- [ ] Editable por el administrador del chatbot.

**Plan de consulta y validador** (pieza clave de seguridad)
- [ ] Nueva intención `consulta_flexible` con plan JSON: modelo, filtros (campo, operador, valor),
      operación (contar, sumar, promedio, mínimo, máximo, listar), agrupación opcional (una) y orden.
- [ ] Validar: modelo y campos en el catálogo, operador compatible con el tipo, valores del tipo
      correcto, máximo de filtros, límite de 15 resultados al listar. Si algo no cuadra, no se ejecuta.
- [ ] Filtros por nombre de cliente o producto (relación de un nivel); sin cruces complejos.

**Ejecución y respuesta**
- [ ] Convertir el plan en dominio de Odoo y usar `search_count`, `read_group` o `search_read`, con
      los permisos del usuario y la tabla de permisos por consulta (punto 11).
- [ ] Respuesta con plantilla; los números siempre vienen de Odoo, nunca de la IA.
- [ ] Mostrar siempre la interpretación: "Interpreté: productos con precio de venta menor a $100.
      Resultado: 42 productos."
- [ ] Registrar en el log el plan, la ruta usada (1 o 2) y el resultado (punto 12).

**Pruebas**
- [ ] Planes válidos de cada operación (contar, sumar, listar, agrupar).
- [ ] Planes rechazados: modelo no permitido, campo sensible, operador inválido para el tipo, valor de
      tipo incorrecto, demasiados filtros.
- [ ] Respeto de permisos y reglas de registro en la Ruta 2.
- [ ] Consultas de la Ruta 2 en el dataset, con resultado esperado.

### Punto 14: límites conocidos del asistente (para el dataset y la tesis)
Preguntas que el asistente **no** responde, incluso con la ruta híbrida. Deben rechazarse o aclararse
sin inventar una respuesta.
- [ ] **Por diseño (seguridad):** acciones o escritura ("Crea una factura", "Confirma el pedido
      S00045", "Envía la factura por correo"); consultas sin permiso; campos sensibles ("¿Cuál es el
      RUC del cliente X?", "¿Cuál es el costo de compra del casco?").
- [ ] **Por alcance (otros módulos):** nómina ("¿Cuánto gana el vendedor Juan?"), compras ("¿Qué le
      compramos al proveedor X?"), saldos bancarios, CRM.
- [ ] **Por complejidad (varios pasos):** márgenes por producto, comparar conjuntos ("clientes que
      compraron cascos pero nunca filtros"), comparar periodos por vendedor. Los listados largos muestran 5
      filas en el chat, con «Ver todo» y descarga en CSV (PR #14).
- [ ] **Por naturaleza (no son datos):** predicciones ("¿Cuánto venderemos el próximo mes?"),
      causas ("¿Por qué bajaron las ventas?"), recomendaciones, notas internas o adjuntos.
- [ ] **Fuera del dominio:** clima, poemas, etc. La conversación libre (punto 8) responde con
      amabilidad e indica el alcance.
- [ ] **Decidir:** si la IA puede responder conocimiento general del negocio ("¿Qué es el IVA?") o si
      se limita al alcance del asistente.
- [ ] Incluir ejemplos de cada categoría en el dataset como "rechazar" o "aclarar" (paso 8 del plan).

### Otros
- [ ] Probar el chat completo en la interfaz web con Gemini real (CU-01 a CU-05).
- [x] Fusionar la rama final en `main` (PR #1).
- [ ] Despliegue en la nube (DigitalOcean con el Student Pack, dominio de Namecheap).
