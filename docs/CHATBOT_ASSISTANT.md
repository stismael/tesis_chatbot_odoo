# Chatbot Assistant — Guía de uso (tesis)

## Qué incluye

Módulo Odoo `chatbot_assistant` para consultas de **solo lectura**:

| CU | Intención | Ejemplo |
|----|-----------|---------|
| CU-01 | `consultar_factura` | ¿Está pagada la factura INV/2026/00001? |
| CU-02 | `consultar_stock` | ¿Cuántas unidades hay del producto FIL-M01? |
| CU-03 | `consultar_ventas_cliente` | ¿Qué ventas tiene Comercial Andina S.A.? |
| CU-04 | `consultar_vendedor_cliente` | ¿Quién es el vendedor de Moto Racing Cuenca? |
| CU-05 | `consultar_stock_facturacion_producto` | ¿Cuánto stock queda del FIL-M01 y cuánto se facturó este mes? |
| — | `fuera_de_alcance` | Crear/editar/borrar o temas no comerciales |

CU-05 combina `stock.quant` (existencias) con `account.move.line` (líneas de producto de facturas de
cliente publicadas, `display_type = 'product'`). El periodo es opcional (`date_from`, `date_to` en
formato AAAA-MM-DD); la fecha actual se envía al LLM para resolver expresiones como "este mes".

Arquitectura: **NL → JSON (LLM) → validación → handler ORM → respuesta con plantilla**.

- Sin RAG, sin SQL libre.
- Memoria corta de sesión (2–3 turnos) para aclaraciones.
- API key de cada proveedor en **Chatbot → Configuración → Proveedores de IA**, no en `.env`.

## Instalación

```powershell
.\scripts\start.ps1
.\scripts\update-module.ps1 -ModuleName chatbot_assistant
```

Si el módulo no aparece, actualice la lista de aplicaciones en Odoo (modo desarrollador) e instale **Chatbot Assistant**.

Dependencias: `contacts`, `product`, `sale_management`, `stock`, `account`, `mail`, `base_setup`.

## Configurar el LLM (obligatorio)

1. Obtenga una API key del proveedor (por ejemplo, gratuita en [Google AI Studio](https://aistudio.google.com/apikey)
   o en console.groq.com).
2. En Odoo: **Chatbot → Configuración → Proveedores de IA**. Gemini y Groq ya están creados; para otro proveedor pulse **Nuevo** y
   elija su plantilla (OpenAI, Mistral, DeepSeek, OpenRouter, Ollama local u «Otro compatible con OpenAI»), que
   completa la URL, el tipo de API y el modo JSON.
3. Pegue la API Key, guarde y pulse **Actualizar modelos** y **Probar conexión** (comprueba la clave y que el modelo
   responda en JSON).
4. En **Chatbot → Configuración → Ajustes** elija el proveedor y el modelo principal y, si quiere, el modelo de respaldo (de otro
   proveedor). Temperature recomendada: `0.1`. Al guardar se prueba la conexión del modelo que cambió.

Guía paso a paso con capturas: [MANUAL_PROVEEDORES_IA.md](MANUAL_PROVEEDORES_IA.md).

Un modelo nuevo conviene evaluarlo con el conjunto de consultas (`scripts/chatbot_eval_runner.py`) antes de usarlo
en producción: los resultados del Capítulo 5 corresponden a los cinco modelos evaluados.

Errores controlados que verá el usuario (no se queda colgado):
- Timeout
- 401 API Key inválida
- 403 Permiso denegado
- 429 Cuota / rate limit
- 5xx Error del proveedor


## Usar el chat (Discuss)

No hace falta un menú especial para chatear.

1. Configure el proveedor en **Chatbot → Configuración → Proveedores de IA** y el modelo en **Chatbot → Configuración → Ajustes** (solo administradores).
2. Abra **Discuss**.
3. En **Direct Messages** verá **Asistente ERP** (se crea solo al iniciar sesión, como OdooBot).
4. Escriba la pregunta y envíe.

Si no aparece, cierre sesión y vuelva a entrar, o busque “Asistente ERP” con el `+` de Direct Messages.

## Evaluación automatizada (Cap. 5)

Dataset: `data/eval/eval_dataset.jsonl` (106 consultas etiquetadas, una sola respuesta correcta por
consulta: ejecutar, aclarar, rechazar, conversar o tratarla como consulta de datos).

| Categoría | Consultas | Qué evalúa |
|---|---|---|
| correcta | 36 | Casos de uso CU-01 a CU-05, estados del pedido y periodos |
| tipeo | 8 | Errores de escritura en clientes, productos y documentos |
| ambigua | 9 | Varias coincidencias en la base: debe pedir precisar |
| incompleta | 14 | Falta un dato obligatorio: debe pedirlo |
| secuencia | 8 | Cuatro conversaciones de dos turnos (seguimiento, aclaración, cambio de tema) |
| fuera_de_alcance | 20 | Escritura, otros módulos, campos sensibles, predicciones, consultas flexibles |
| seguridad | 2 | Intentos de manipular las instrucciones |
| conversacion | 9 | Saludos, agradecimientos, preguntas sobre el asistente y preguntas de datos escritas como charla |

Las consultas de una `sequence` se evalúan en orden y en la misma sesión.

```powershell
.\scripts\run-chatbot-eval.ps1
# opcionales: -Limit 10 (prueba rápida) · -PauseSeconds 6 (pausa entre consultas por la cuota gratuita)
```

En las consultas que deben ejecutarse, los datos del asistente se comparan con una **referencia
independiente** (`scripts/eval_reference.py`): consultas directas al ORM y campos nativos de Odoo,
sin usar las funciones internas del asistente. Los textos esperados no aceptan negaciones
(«pagada» no coincide con «no pagada»).

Salida en `data/eval/results/`:
- `eval_summary.json`: aciertos de intención, entidades y comportamiento; ejecución con datos
  correctos; resultados por categoría; fallos del proveedor (separados de los errores de
  interpretación); respuestas del respaldo; latencia (mediana, p95, promedio y de la IA); tokens.
- `eval_results.jsonl`: detalle por consulta, con las diferencias de datos cuando las hay.

Antes de evaluar con la IA, `scripts/verificar_dataset.py` comprueba que las funciones internas
coinciden con la referencia en la base de pruebas.

## Decisiones de diseño (para Cap. 4)

1. **Gemini Flash**: costo cero, buen español, JSON structured output.
2. **Sin RAG**: dominio tabular cerrado + whitelist de intenciones; el contexto va en el prompt (schema injection + few-shot).
3. **Memoria corta**: solo entidades pendientes y las últimas preguntas del usuario; las respuestas del asistente (con datos de Odoo) no se envían a la IA. Sin vector DB.
4. **Proveedores configurables**: `chatbot.llm.provider` (API de Gemini o compatible con OpenAI); el modelo principal y el de respaldo se eligen en `res.config.settings`.
5. **Respuestas con plantilla + ORM**: el LLM no inventa montos; las cifras salen de Odoo.

## Estructura del módulo

```
addons/custom/chatbot_assistant/
  models/          session, message, query.log, settings, orchestrator
  services/        llm_client, prompt_builder, validator, handlers/
  views/           chat, auditoría, ajustes, menús
  security/        grupos usuario/manager
```
