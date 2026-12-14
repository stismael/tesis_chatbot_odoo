# -*- coding: utf-8 -*-
"""
Cliente LLM con errores tipados, listado de modelos y prueba de conexión.

Habla dos "idiomas" de API: la API propia de Google Gemini y la API compatible con OpenAI, que usan
Groq, OpenAI, Mistral, DeepSeek, OpenRouter y Ollama, entre otros. Cada proveedor configurado en
Odoo (modelo chatbot.llm.provider) indica cuál usa, su URL, su API key y cómo pedir la salida JSON.
"""
import json
import logging
import socket
import time
import urllib.error
import urllib.parse
import urllib.request

_logger = logging.getLogger(__name__)

PARAM_PREFIX = "chatbot_assistant"
# gemini-2.5-flash dejó de estar disponible para cuentas nuevas (noviembre de 2026). En la evaluación
# real con el dataset, gemini-3.1-flash-lite obtuvo el mejor acierto y la menor latencia de los
# modelos de Gemini disponibles.
DEFAULT_GEMINI_MODEL = "gemini-3.1-flash-lite"
# llama-3.3-70b-versatile fue retirado por Groq (noviembre de 2026). gpt-oss-120b obtuvo el mismo
# acierto que qwen3.8-27b en la evaluación con el dataset y es el modelo más grande disponible.
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
RETIRED_GROQ_MODELS = ("llama-3.3-70b-versatile",)
RETIRED_GEMINI_MODELS = ("gemini-2.5-flash",)
RETIRED_MODELS = {"groq": RETIRED_GROQ_MODELS, "gemini": RETIRED_GEMINI_MODELS}
DEFAULT_MODELS = {"groq": DEFAULT_GROQ_MODEL, "gemini": DEFAULT_GEMINI_MODEL}

# Plantillas de proveedores conocidos. Los datos salen de la documentación oficial de cada proveedor
# (revisada en diciembre de 2026); el administrador puede cambiarlos al crear el proveedor.
# json_mode: cómo se pide la salida JSON en la API compatible con OpenAI:
#   json_schema = esquema estricto (garantiza la estructura), json_object = modo JSON (garantiza JSON
#   válido, no la estructura), prompt = solo la instrucción del prompt (para modelos sin modo JSON).
# El validador del módulo revisa siempre la salida, cualquiera sea el modo.
PROVIDER_TEMPLATES = {
    "gemini": {
        "name": "Google Gemini", "api_type": "gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta", "json_mode": "json_schema",
        "requires_key": True, "key_prefix": "AIza", "default_model": DEFAULT_GEMINI_MODEL,
        "pricing_url": "https://ai.google.dev/gemini-api/docs/pricing",
        "docs_url": "https://ai.google.dev/gemini-api/docs/structured-output",
    },
    "groq": {
        # Modo JSON, como en la evaluación de la tesis. Groq admite esquema estricto solo en algunos
        # modelos (gpt-oss-20b, gpt-oss-120b y qwen3.8-27b, según su documentación).
        "name": "Groq", "api_type": "openai",
        "base_url": "https://api.groq.com/openai/v1", "json_mode": "json_object",
        "requires_key": True, "key_prefix": "gsk_", "default_model": DEFAULT_GROQ_MODEL,
        "pricing_url": "https://groq.com/pricing",
        "docs_url": "https://console.groq.com/docs/structured-outputs",
    },
    "openai": {
        "name": "OpenAI", "api_type": "openai",
        "base_url": "https://api.openai.com/v1", "json_mode": "json_schema", "requires_key": True,
        "docs_url": "https://developers.openai.com/api/docs/guides/structured-outputs",
    },
    "mistral": {
        "name": "Mistral AI", "api_type": "openai",
        "base_url": "https://api.mistral.ai/v1", "json_mode": "json_schema", "requires_key": True,
        "docs_url": "https://docs.mistral.ai/inference/conversations/structured-output/custom",
    },
    "deepseek": {
        # DeepSeek documenta solo el modo JSON (json_object), no el esquema.
        "name": "DeepSeek", "api_type": "openai",
        "base_url": "https://api.deepseek.com", "json_mode": "json_object", "requires_key": True,
        "docs_url": "https://api-docs.deepseek.com/guides/json_mode",
    },
    "openrouter": {
        # El esquema solo lo admiten algunos modelos y depende del proveedor que atienda la consulta;
        # con la instrucción del prompt funciona con cualquier modelo.
        "name": "OpenRouter", "api_type": "openai",
        "base_url": "https://openrouter.ai/api/v1", "json_mode": "prompt", "requires_key": True,
        "pricing_url": "https://openrouter.ai/models",
        "docs_url": "https://openrouter.ai/docs/guides/features/structured-outputs",
    },
    "ollama": {
        # Modelos locales: Ollama no exige API key en su API compatible con OpenAI.
        "name": "Ollama (local)", "api_type": "openai",
        "base_url": "http://localhost:11434/v1", "json_mode": "json_object", "requires_key": False,
        "docs_url": "https://docs.ollama.com/api/openai-compatibility",
    },
    "custom": {
        "name": "Otro compatible con OpenAI", "api_type": "openai",
        "base_url": "", "json_mode": "json_object", "requires_key": True,
    },
}
API_TYPES = [("gemini", "API de Google Gemini"), ("openai", "Compatible con OpenAI")]
JSON_MODES = [
    ("json_schema", "Esquema JSON estricto"),
    ("json_object", "Modo JSON"),
    ("prompt", "Solo instrucción en el prompt"),
]
DEFAULT_TIMEOUT = 20
MAX_RETRIES = 1  # un reintento ante timeout / cuota / 5xx (peor caso: 2 × timeout + pausa)
RETRY_BASE_DELAY_SEC = 1.5
# Fallos de disponibilidad del modelo principal que hacen responder al modelo de respaldo.
# Una respuesta defectuosa (JSON inválido, bloqueada) no lo activa: el modelo sí respondió.
FALLBACK_CODES = ("timeout", "network", "rate_limit", "server", "forbidden_network", "auth", "model", "generic")
# Cloudflare (Groq) bloquea el User-Agent por defecto de urllib ("Python-urllib/…") con 403 / 1010.
HTTP_USER_AGENT = (
    "odoo18-chatbot-assistant/1.0 (+https://github.com/stismael/tesis_chatbot_odoo; thesis)"
)

# Mensajes para el chat (tono humano, sin jerga técnica).
USER_MESSAGES = {
    "inactive": (
        "El asistente está desactivado por ahora. "
        "Pide al administrador que lo active en Ajustes."
    ),
    "missing_key": (
        "Todavía no puedo responder: falta configurar el servicio de IA. "
        "Avísale al administrador."
    ),
    "timeout": (
        "Ahora mismo no pude responder a tiempo. "
        "¿Puedes intentar de nuevo en un momento?"
    ),
    "network": (
        "No pude conectarme al servicio de IA. "
        "Revisa tu conexión e intenta de nuevo."
    ),
    "rate_limit": (
        "Hay mucha demanda en este momento. "
        "Espera un minuto e intenta otra vez."
    ),
    "auth": (
        "Hay un problema con la configuración del asistente. "
        "Avísale al administrador."
    ),
    "forbidden_network": (
        "No pude conectar con el servicio de IA por un bloqueo de red. "
        "Intenta de nuevo en un momento."
    ),
    "model": (
        "Hay un problema con el modelo de IA configurado. "
        "Avísale al administrador."
    ),
    "server": (
        "El servicio de IA no está disponible por ahora. "
        "Intenta de nuevo un poco más tarde."
    ),
    "invalid_json": (
        "No logré interpretar bien tu consulta. "
        "¿Puedes formularla de otra forma?"
    ),
    "blocked": (
        "No pude procesar esa consulta. "
        "Prueba reformularla con otras palabras."
    ),
    "bad_response": (
        "Recibí una respuesta inesperada del servicio de IA. "
        "Intenta de nuevo en un momento."
    ),
    "generic": (
        "No pude responder tu mensaje ahora. "
        "Intenta de nuevo en un momento."
    ),
}

# Mensajes para Ajustes / diagnóstico (más concretos).
ADMIN_MESSAGES = {
    "inactive": "El asistente está desactivado en Ajustes → Chatbot.",
    "missing_key": "Indique la API Key antes de continuar.",
    "timeout": "Timeout: el proveedor de IA no respondió a tiempo.",
    "network": "No se pudo conectar con el proveedor LLM (red).",
    "rate_limit": "Cuota/límite alcanzado (HTTP 429). Espere o cambie de modelo.",
    "auth": (
        "API Key inválida o sin permiso (401/403). "
        "Compruebe que la clave sea del proveedor elegido "
        "(Gemini: Google AI Studio; Groq: console.groq.com, suele empezar por gsk_) "
        "y péguela de nuevo en Proveedores de IA antes de probar."
    ),
    "forbidden_network": (
        "El proveedor bloqueó la petición de red (403). "
        "No es un problema de la API Key: revise firewall/proxy o reinicie Odoo."
    ),
    "model": "Modelo no encontrado o no disponible (404).",
    "server": "Error del proveedor de IA (5xx). Reintente más tarde.",
    "invalid_json": "El modelo no devolvió un JSON válido.",
    "blocked": "El proveedor rechazó la solicitud (promptFeedback).",
    "bad_response": "Respuesta inesperada del proveedor LLM.",
    "generic": "Error al llamar al proveedor LLM.",
    "missing_model": "Indique el modelo antes de probar la conexión.",
    "model_not_found": (
        "El modelo indicado no aparece en la lista del proveedor. "
        "Use 'Listar modelos' y elija uno Flash disponible."
    ),
}


class LLMClientError(Exception):
    """Error controlado del proveedor LLM."""

    def __init__(self, code, message=None, admin_message=None):
        self.code = code
        key = code if isinstance(code, str) else None
        self.message = message or USER_MESSAGES.get(key) or USER_MESSAGES["generic"]
        self.admin_message = (
            admin_message
            or ADMIN_MESSAGES.get(key)
            or (message if message else ADMIN_MESSAGES["generic"])
        )
        super().__init__(self.message)


try:
    from odoo.exceptions import UserError as _UserErrorBase
except ImportError:  # pruebas unitarias sin Odoo
    _UserErrorBase = RuntimeError


class ChatbotLLMError(_UserErrorBase):
    """Error mostrado al usuario que conserva el código técnico para las métricas."""

    def __init__(self, message, code="generic"):
        super().__init__(message)
        self.code = code


def _user_error(message, code="generic"):
    return ChatbotLLMError(message, code)


def _is_retryable(exc):
    code = getattr(exc, "code", None)
    if code in ("timeout", "rate_limit", "server", "network"):
        return True
    if isinstance(code, int) and (code == 429 or code >= 500):
        return True
    return False


def provider_connection(env, provider):
    """
    Datos de conexión de un proveedor configurado (chatbot.llm.provider): tipo de API, URL, API key y
    modo JSON. Si el proveedor no existe, usa su plantilla sin API key.
    """
    data = None
    try:
        Provider = env["chatbot.llm.provider"]
    except KeyError:
        Provider = None
    if Provider is not None:
        data = Provider.sudo()._llm_connection(provider)
    if not data:
        template = PROVIDER_TEMPLATES.get(provider) or PROVIDER_TEMPLATES["custom"]
        data = {
            "provider_label": template["name"],
            "api_type": template["api_type"],
            "base_url": template["base_url"],
            "api_key": "",
            "json_mode": template["json_mode"],
            "requires_key": template["requires_key"],
        }
    return data


def default_model_for(provider):
    return (PROVIDER_TEMPLATES.get(provider) or {}).get("default_model") or ""


def get_chatbot_config(env):
    """Lee la configuración del chatbot desde ir.config_parameter (Ajustes) y el proveedor elegido."""
    icp = env["ir.config_parameter"].sudo()
    active = icp.get_param(f"{PARAM_PREFIX}.active", "True")
    provider = icp.get_param(f"{PARAM_PREFIX}.provider", "gemini") or "gemini"
    default_model = default_model_for(provider)
    return {
        **provider_connection(env, provider),
        "active": str(active).lower() in ("1", "true", "yes"),
        "provider": provider,
        "model": icp.get_param(f"{PARAM_PREFIX}.model", default_model) or default_model,
        "temperature": float(icp.get_param(f"{PARAM_PREFIX}.temperature", "0.1") or 0.1),
        "timeout": int(
            icp.get_param(f"{PARAM_PREFIX}.timeout", str(DEFAULT_TIMEOUT)) or DEFAULT_TIMEOUT
        ),
    }


def get_fallback_config(env, resolve_key=True):
    """
    Configuración del modelo de respaldo. La API key es la de su proveedor: si es el mismo proveedor
    que el principal, comparten la clave. (resolve_key se conserva por compatibilidad.)
    """
    icp = env["ir.config_parameter"].sudo()
    primary = get_chatbot_config(env)
    provider = icp.get_param(f"{PARAM_PREFIX}.fallback_provider", "groq") or "groq"
    default_model = default_model_for(provider)
    active = icp.get_param(f"{PARAM_PREFIX}.fallback_active", "False")
    return {
        **provider_connection(env, provider),
        "active": str(active).lower() in ("1", "true", "yes"),
        "provider": provider,
        "model": icp.get_param(f"{PARAM_PREFIX}.fallback_model", default_model) or default_model,
        "temperature": primary["temperature"],
        "timeout": primary["timeout"],
    }


def _complete_once(config, system_prompt, user_message, meta, response_schema=None,
                   max_retries=MAX_RETRIES, retry_timeouts=True):
    """Llama a un modelo con sus reintentos. Lanza LLMClientError si no logra una respuesta JSON."""
    provider = config["provider"] or "gemini"
    attempts = 1 + max_retries
    for attempt in range(attempts):
        meta["retries"] = attempt
        try:
            usage = {}
            raw = _call_provider(config, system_prompt, user_message, usage=usage,
                                 response_schema=response_schema)
            meta.update(usage)
            return _parse_json_response(raw)
        except LLMClientError as exc:
            last = attempt >= attempts - 1
            if not _is_retryable(exc) or last or (exc.code == "timeout" and not retry_timeouts):
                _logger.warning(
                    "LLM falló (%s/%s, code=%s attempt=%s/%s): %s",
                    provider, config["model"], exc.code, attempt + 1, attempts, exc.admin_message,
                )
                raise
            delay = RETRY_BASE_DELAY_SEC * (2 ** attempt)
            _logger.warning(
                "LLM reintento %s/%s en %.1fs (code=%s): %s",
                attempt + 1, attempts, delay, exc.code, exc.admin_message,
            )
            time.sleep(delay)
    raise LLMClientError("generic")


def _error_code(exc):
    return exc.code if isinstance(exc.code, str) else "generic"


def complete_json(env, system_prompt, user_message, meta=None, response_schema=None):
    """
    Llama al LLM configurado y espera una respuesta JSON (con reintentos).
    Si el modelo principal no está disponible y hay un modelo de respaldo activo, responde el respaldo.
    Si se pasa `meta` (dict), se completa con provider, model, retries, tokens, fallback_used y
    primary_error (código del fallo del principal cuando se usó el respaldo).
    `response_schema` (formato de Gemini) obliga al modelo a respetar la estructura del JSON.
    """
    meta = meta if meta is not None else {}
    config = get_chatbot_config(env)
    provider = config["provider"] or "gemini"
    meta.update({"provider": provider, "model": config["model"], "retries": 0, "fallback_used": False})
    if not config["active"]:
        raise _user_error(USER_MESSAGES["inactive"], "inactive")
    if not _has_key(config):
        raise _user_error(USER_MESSAGES["missing_key"], "missing_key")

    fallback = get_fallback_config(env)
    use_fallback = bool(fallback["active"] and _has_key(fallback) and fallback["model"])
    try:
        # Con respaldo, el principal no se reintenta: se pasa directo al respaldo para no alargar la espera.
        return _complete_once(config, system_prompt, user_message, meta, response_schema,
                              max_retries=0 if use_fallback else MAX_RETRIES)
    except LLMClientError as exc:
        code = _error_code(exc)
        if not use_fallback or code not in FALLBACK_CODES:
            raise _user_error(exc.message, code) from exc

    _logger.warning("LLM principal no disponible (code=%s): responde el modelo de respaldo %s/%s",
                    code, fallback["provider"], fallback["model"])
    meta.update({
        "provider": fallback["provider"], "model": fallback["model"], "retries": 0,
        "fallback_used": True, "primary_error": code,
        "tokens_prompt": 0, "tokens_output": 0, "tokens_thinking": 0,
    })
    try:
        return _complete_once(fallback, system_prompt, user_message, meta, response_schema,
                              retry_timeouts=False)
    except LLMClientError as exc:
        raise _user_error(exc.message, _error_code(exc)) from exc


def _has_key(config):
    """La API key es obligatoria salvo en proveedores que no la piden (Ollama local)."""
    return bool((config.get("api_key") or "").strip()) or config.get("requires_key") is False


def _connection_parts(config):
    return {
        "provider": config.get("provider") or "gemini",
        "api_type": config.get("api_type") or "gemini",
        "base_url": (config.get("base_url") or "").strip(),
        "api_key": (config.get("api_key") or "").strip(),
        "json_mode": config.get("json_mode") or "json_object",
        "requires_key": config.get("requires_key", True),
        "timeout": int(config.get("timeout") or DEFAULT_TIMEOUT),
    }


# Prueba de conexión: además de responder, el modelo debe devolver JSON en el modo configurado.
PING_SYSTEM = 'Responde solo con JSON: {"ok": true}'
PING_SCHEMA_SYSTEM = (
    "Responde solo con un objeto JSON que cumpla el esquema: intent \"conversacion\", status \"ready\", "
    "todas las entidades en null, missing_entities vacío y reply \"ok\"."
)


def test_connection(config):
    """
    Valida API key + modelo con una petición mínima.
    Retorna dict: ok, provider, model, latency_ms, message, models (opcional).
    """
    started = time.perf_counter()
    parts = _connection_parts(config)
    model = (config.get("model") or "").strip()

    if not _has_key(parts):
        raise LLMClientError("missing_key")
    if not model:
        raise LLMClientError("missing_model", admin_message=ADMIN_MESSAGES["missing_model"])

    try:
        models = list_models(config)
        if parts["api_type"] == "gemini":
            ids_plain = {m["id"].replace("models/", "") for m in models}
            if model.replace("models/", "") not in ids_plain:
                raise LLMClientError(
                    "model_not_found",
                    admin_message=ADMIN_MESSAGES["model_not_found"],
                )
            _call_gemini(
                dict(parts, model=model.replace("models/", ""), temperature=0.0),
                PING_SYSTEM,
                "ping",
            )
        else:
            ping = dict(parts, model=model, temperature=0.0)
            if parts["json_mode"] == "json_schema":
                from .prompt_builder import RESPONSE_SCHEMA
                raw = _call_openai(ping, PING_SCHEMA_SYSTEM, "hola", response_schema=RESPONSE_SCHEMA)
            else:
                raw = _call_openai(ping, PING_SYSTEM, "ping")
            # Un modelo que no devuelve JSON en el modo elegido no sirve al asistente.
            _parse_json_response(raw)
    except LLMClientError:
        raise
    except Exception as exc:
        _logger.exception("test_connection unexpected")
        raise LLMClientError(
            "generic",
            admin_message="Error inesperado al probar la conexión: %s" % exc,
        ) from exc

    latency_ms = int((time.perf_counter() - started) * 1000)
    template = PROVIDER_TEMPLATES.get(parts["provider"]) or {}
    provider_label = config.get("provider_label") or template.get("name") or parts["provider"]
    return {
        "ok": True,
        "provider": provider_label,
        "model": model.replace("models/", ""),
        "latency_ms": latency_ms,
        "message": "Conexión exitosa",
        "models": models,
    }


def list_models(config):
    """Lista los modelos de texto del proveedor (API de Gemini o compatible con OpenAI)."""
    parts = _connection_parts(config)
    if not _has_key(parts):
        raise LLMClientError("missing_key")
    if parts["api_type"] == "gemini":
        return list_gemini_models(parts["api_key"], parts["timeout"])
    return list_openai_models(parts["base_url"], parts["api_key"], parts["timeout"], parts["provider"])


# Fragmentos de ID de modelos que no generan texto (audio, imágenes, embeddings, moderación).
NON_TEXT_MARKERS = ("tts", "image", "audio", "live", "embed", "whisper", "guard", "orpheus", "playai",
                    "moderation", "rerank", "transcribe", "dall-e")

PRICING_URLS = {code: t["pricing_url"] for code, t in PROVIDER_TEMPLATES.items() if t.get("pricing_url")}

# La API no dice si un modelo es gratuito. Estas pistas son solo orientativas
# (documentación pública / free tier típico) y pueden cambiar.
GEMINI_FREE_MARKERS = ("flash", "flash-lite", "gemma", "lite")
GEMINI_PAID_MARKERS = ("-pro", "ultra", "imagen", "veo")


def is_text_model(model_id):
    mid = (model_id or "").lower()
    return not any(marker in mid for marker in NON_TEXT_MARKERS)


def pricing_hint(provider, model_id):
    """
    Estimación de gratuidad para el catálogo.
    Retorna: 'free' | 'paid' | 'unknown'
    """
    mid = (model_id or "").lower()
    provider = (provider or "").lower()
    if provider == "groq":
        # Groq ofrece free tier de desarrollador con límites; la mayoría de chat models aplica.
        return "free" if is_text_model(mid) else "unknown"
    if provider == "gemini":
        if any(m in mid for m in GEMINI_PAID_MARKERS) and "flash" not in mid:
            return "paid"
        if any(m in mid for m in GEMINI_FREE_MARKERS):
            return "free"
        return "unknown"
    return "unknown"


def list_gemini_models(api_key, timeout=None):
    """Modelos de texto de Google Gemini; recorre todas las páginas del listado."""
    timeout = DEFAULT_TIMEOUT if timeout is None else timeout
    base_url = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=100"
    result = []
    page_token = None
    for _page in range(20):  # límite de seguridad
        url = base_url + ("&pageToken=%s" % urllib.parse.quote(page_token) if page_token else "")
        data = _http_json_get(url, timeout, headers={"x-goog-api-key": api_key})
        for item in data.get("models") or []:
            methods = item.get("supportedGenerationMethods") or []
            if "generateContent" not in methods:
                continue
            name = (item.get("name") or "").replace("models/", "")
            if not name or not is_text_model(name):
                continue
            result.append({
                "id": name,
                "display_name": item.get("displayName") or name,
                "description": (item.get("description") or "")[:200],
                "input_token_limit": int(item.get("inputTokenLimit") or 0),
                "output_token_limit": int(item.get("outputTokenLimit") or 0),
                "pricing_hint": pricing_hint("gemini", name),
            })
        page_token = data.get("nextPageToken")
        if not page_token:
            break
    result.sort(key=lambda m: (
        0 if m.get("pricing_hint") == "free" else 1,
        0 if "flash" in m["id"].lower() else 1,
        m["id"],
    ))
    return result


def list_openai_models(base_url, api_key, timeout=None, provider=""):
    """
    Modelos de texto de una API compatible con OpenAI (GET {base_url}/models): Groq, OpenAI, Mistral,
    DeepSeek, OpenRouter, Ollama... Se omiten los inactivos y los que no generan texto.
    """
    timeout = DEFAULT_TIMEOUT if timeout is None else timeout
    if not base_url:
        raise LLMClientError("generic", admin_message="Indique la URL base de la API del proveedor.")
    url = base_url.rstrip("/") + "/models"
    headers = {"Authorization": "Bearer %s" % api_key} if api_key else {}
    data = _http_json_get(url, timeout, headers=headers)
    result = []
    for item in data.get("data") or []:
        mid = item.get("id") or ""
        if not mid or item.get("active") is False or not is_text_model(mid):
            continue
        result.append({
            "id": mid,
            "display_name": item.get("name") or mid,
            "description": (item.get("owned_by") or item.get("description") or "")[:200],
            "input_token_limit": int(item.get("context_window") or item.get("context_length") or 0),
            "output_token_limit": int(item.get("max_completion_tokens") or 0),
            "pricing_hint": pricing_hint(provider, mid),
        })
    result.sort(key=lambda m: m["id"])
    return result


def list_groq_models(api_key, timeout=None):
    """Modelos de texto activos de Groq (sin audio ni moderación)."""
    return list_openai_models(PROVIDER_TEMPLATES["groq"]["base_url"], api_key, timeout, "groq")


def suggest_default_model(models, provider="gemini"):
    ids = [m["id"] for m in models]
    if provider == "groq":
        for preferred in (DEFAULT_GROQ_MODEL, "openai/gpt-oss-20b", "qwen/qwen3.8-27b"):
            if preferred in ids:
                return preferred
        return ids[0] if ids else DEFAULT_GROQ_MODEL
    for preferred in (
        DEFAULT_GEMINI_MODEL,
        "gemini-flash-lite-latest",
        "gemini-flash-latest",
    ):
        if preferred in ids:
            return preferred
    for mid in ids:
        if "flash" in mid.lower() and "image" not in mid.lower() and "tts" not in mid.lower():
            return mid
    return ids[0] if ids else DEFAULT_GEMINI_MODEL


def _parse_json_response(raw_text):
    text = (raw_text or "").strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            try:
                data = json.loads(text[start : end + 1])
            except json.JSONDecodeError as exc:
                _logger.warning("LLM JSON inválido: %s", text[:500])
                raise LLMClientError("invalid_json") from exc
        else:
            _logger.warning("LLM respuesta no JSON: %s", text[:500])
            raise LLMClientError("invalid_json")

    if not isinstance(data, dict):
        raise LLMClientError("invalid_json")
    return data


def _map_http_error(code, err_body=""):
    body_l = (err_body or "").lower()
    # Cloudflare / WAF delante de Groq: 403 con "error code: 1010" (User-Agent bloqueado).
    if code == 403 and (
        "error code: 1010" in body_l
        or "cloudflare" in body_l
        or "attention required" in body_l
    ):
        return LLMClientError("forbidden_network")
    if code == 401 or "api key not valid" in body_l or "invalid api key" in body_l:
        return LLMClientError("auth")
    if code == 403:
        # 403 de la API (permiso) vs red: si el cuerpo parece JSON de Groq/OpenAI, es auth.
        if "invalid_api_key" in body_l or "incorrect api key" in body_l or '"error"' in body_l:
            return LLMClientError("auth")
        return LLMClientError("forbidden_network")
    if code == 404:
        return LLMClientError("model")
    if code == 429:
        return LLMClientError("rate_limit")
    if code >= 500:
        return LLMClientError("server")
    if code in (400, 422):
        # Petición rechazada: suele ser un parámetro que el modelo no admite (por ejemplo, el modo JSON).
        return LLMClientError("generic", admin_message=(
            "El proveedor rechazó la petición (HTTP %s): %s. Revise el modelo o el modo JSON del proveedor."
            % (code, (err_body or "").strip()[:300])
        ))
    return LLMClientError(
        "generic",
        admin_message="Error al llamar al proveedor LLM (HTTP %s)." % code,
    )


def _default_http_headers(extra=None):
    headers = {
        "Content-Type": "application/json",
        "User-Agent": HTTP_USER_AGENT,
        "Accept": "application/json",
    }
    if extra:
        headers.update(extra)
    return headers


def _http_json_get(url, timeout, headers=None):
    req_headers = _default_http_headers(headers)
    req = urllib.request.Request(url, headers=req_headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except socket.timeout as exc:
        raise LLMClientError("timeout") from exc
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        _logger.error("LLM HTTP GET %s: %s", exc.code, err_body[:800])
        raise _map_http_error(exc.code, err_body) from exc
    except urllib.error.URLError as exc:
        reason = str(getattr(exc, "reason", exc))
        if "timed out" in reason.lower():
            raise LLMClientError("timeout") from exc
        _logger.error("LLM red GET: %s", exc)
        raise LLMClientError("network") from exc


def _http_json(url, payload, headers, timeout):
    body = json.dumps(payload).encode("utf-8")
    req_headers = _default_http_headers(headers)
    req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except socket.timeout as exc:
        raise LLMClientError("timeout") from exc
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        _logger.error("LLM HTTP %s: %s", exc.code, err_body[:800])
        raise _map_http_error(exc.code, err_body) from exc
    except urllib.error.URLError as exc:
        reason = str(getattr(exc, "reason", exc))
        if "timed out" in reason.lower():
            raise LLMClientError("timeout") from exc
        _logger.error("LLM red: %s", exc)
        raise LLMClientError("network") from exc


def _gemini_usage(data):
    meta = (data or {}).get("usageMetadata") or {}
    return {
        "tokens_prompt": int(meta.get("promptTokenCount") or 0),
        "tokens_output": int(meta.get("candidatesTokenCount") or 0),
        "tokens_thinking": int(meta.get("thoughtsTokenCount") or 0),
    }


def _openai_usage(data):
    meta = (data or {}).get("usage") or {}
    return {
        "tokens_prompt": int(meta.get("prompt_tokens") or 0),
        "tokens_output": int(meta.get("completion_tokens") or 0),
        "tokens_thinking": 0,
    }


_groq_usage = _openai_usage


def _gemini_can_disable_thinking(model):
    """Gemini 2.5 Flash y Flash-Lite permiten apagar el razonamiento; 2.5 Pro y otros no."""
    return model.lower().startswith("gemini-2.5-flash")


def _gemini_generation_config(model, temperature, response_schema=None):
    generation = {
        "temperature": temperature,
        "responseMimeType": "application/json",
    }
    if response_schema:
        generation["responseSchema"] = response_schema
    if _gemini_can_disable_thinking(model):
        # Clasificar y extraer datos no requiere razonar: sin "pensamiento" responde más rápido.
        generation["thinkingConfig"] = {"thinkingBudget": 0}
    return generation


def _call_gemini(config, system_prompt, user_message, usage=None, response_schema=None):
    model = (config.get("model") or DEFAULT_GEMINI_MODEL).replace("models/", "")
    api_key = config["api_key"]
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "%s:generateContent" % urllib.parse.quote(model)
    )
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_message}]}],
        "generationConfig": _gemini_generation_config(model, config["temperature"], response_schema),
    }
    headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
    data = _http_json(url, payload, headers, config["timeout"])
    if usage is not None:
        usage.update(_gemini_usage(data))
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError) as exc:
        _logger.error("Respuesta Gemini inesperada: %s", data)
        if isinstance(data, dict) and data.get("promptFeedback"):
            raise LLMClientError("blocked") from exc
        raise LLMClientError("bad_response") from exc


def to_json_schema(schema):
    """
    Convierte el esquema de respuesta (formato de Gemini: tipos en mayúsculas y nullable) a JSON Schema
    estricto, como lo exigen OpenAI, Mistral o Groq en modo estricto: todas las propiedades requeridas,
    additionalProperties en false y null como tipo permitido en los campos opcionales.
    """
    kind = (schema.get("type") or "").lower()
    if kind == "object":
        properties = {key: to_json_schema(value) for key, value in schema.get("properties", {}).items()}
        result = {"type": "object", "properties": properties, "required": list(properties),
                  "additionalProperties": False}
    elif kind == "array":
        result = {"type": "array", "items": to_json_schema(schema.get("items") or {"type": "STRING"})}
    else:
        result = {"type": kind}
    if "enum" in schema:
        result["enum"] = list(schema["enum"])
    if schema.get("nullable"):
        result["type"] = [result["type"], "null"]
        if "enum" in result:
            result["enum"] = result["enum"] + [None]
    return result


def _response_format(json_mode, response_schema):
    if json_mode == "json_schema" and response_schema:
        return {"type": "json_schema", "json_schema": {
            "name": "consulta_erp", "strict": True, "schema": to_json_schema(response_schema),
        }}
    if json_mode == "prompt":
        return None
    return {"type": "json_object"}


def _call_openai(config, system_prompt, user_message, usage=None, response_schema=None):
    """Chat completions de una API compatible con OpenAI (POST {base_url}/chat/completions)."""
    model = config.get("model") or DEFAULT_GROQ_MODEL
    base_url = (config.get("base_url") or PROVIDER_TEMPLATES["groq"]["base_url"]).rstrip("/")
    url = base_url + "/chat/completions"
    payload = {
        "model": model,
        "temperature": config["temperature"],
    }
    response_format = _response_format(config.get("json_mode") or "json_object", response_schema)
    if response_format:
        payload["response_format"] = response_format
    payload["messages"] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]
    headers = {"Content-Type": "application/json"}
    if config.get("api_key"):
        headers["Authorization"] = "Bearer %s" % config["api_key"]
    data = _http_json(url, payload, headers, config["timeout"])
    if usage is not None:
        usage.update(_openai_usage(data))
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        _logger.error("Respuesta inesperada de %s: %s", base_url, data)
        raise LLMClientError("bad_response") from exc


def _call_provider(config, system_prompt, user_message, usage=None, response_schema=None):
    """Llama al modelo según el tipo de API de su proveedor."""
    if (config.get("api_type") or "gemini") == "gemini":
        return _call_gemini(config, system_prompt, user_message, usage=usage, response_schema=response_schema)
    return _call_openai(config, system_prompt, user_message, usage=usage, response_schema=response_schema)
