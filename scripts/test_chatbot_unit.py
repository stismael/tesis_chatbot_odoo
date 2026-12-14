# -*- coding: utf-8 -*-
"""Unit-style checks for validator/prompt (no Odoo required)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "addons" / "custom" / "chatbot_assistant"))

from services.validator import validate_llm_output, merge_pending_entities  # noqa: E402


def test_ready_factura():
    data = {
        "intent": "consultar_factura",
        "entities": {"invoice_number": "INV/2026/00001"},
        "status": "ready",
        "missing_entities": [],
    }
    v = validate_llm_output(data)
    assert v["ok"] and v["status"] == "ready"
    assert v["entities"]["invoice_number"] == "INV/2026/00001"


def test_missing_stock():
    data = {
        "intent": "consultar_stock",
        "entities": {},
        "status": "ready",
        "missing_entities": [],
    }
    v = validate_llm_output(data)
    assert v["status"] == "missing_information"


def test_reject_unknown_intent():
    data = {"intent": "borrar_todo", "entities": {}, "status": "ready"}
    v = validate_llm_output(data)
    assert v["intent"] == "fuera_de_alcance"
    assert v["status"] == "rejected"


def test_merge_pending():
    pending = {"customer_name": "Comercial Andina S.A.", "invoice_number": None}
    new = {"invoice_number": "INV/2026/00001", "customer_name": None}
    merged = merge_pending_entities(pending, new)
    assert merged["customer_name"] == "Comercial Andina S.A."
    assert merged["invoice_number"] == "INV/2026/00001"


def test_stock_facturacion_requires_product():
    data = {
        "intent": "consultar_stock_facturacion_producto",
        "entities": {"date_from": "2026-07-01", "date_to": "2026-07-31"},
        "status": "ready",
    }
    v = validate_llm_output(data)
    assert v["status"] == "missing_information"
    assert "product_name" in v["missing_entities"]

    data["entities"]["product_code"] = "FIL-M01"
    v = validate_llm_output(data)
    assert v["status"] == "ready"
    assert v["entities"]["product_code"] == "FIL-M01"


def test_dates_normalized():
    data = {
        "intent": "consultar_stock_facturacion_producto",
        "entities": {"product_code": "FIL-M01", "date_from": "2026-07-01T00:00:00", "date_to": "julio"},
        "status": "ready",
    }
    v = validate_llm_output(data)
    assert v["entities"]["date_from"] == "2026-07-01"
    assert v["entities"]["date_to"] is None


def test_prompt_includes_today():
    from services.prompt_builder import ALLOWED_INTENTS, build_user_payload
    assert "consultar_stock_facturacion_producto" in ALLOWED_INTENTS
    assert "Fecha actual: 2026-07-15" in build_user_payload("stock FIL-M01", today="2026-07-15")


def test_dataset_loads():
    path = ROOT / "data" / "eval" / "eval_dataset.jsonl"
    n = 0
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                json.loads(line)
                n += 1
    assert n >= 50, n


def test_http_error_mapping():
    from services.llm_client import _map_http_error
    assert _map_http_error(401).code == "auth"
    # 403 con cuerpo JSON de la API = clave sin permiso; 403 de Cloudflare (1010) = bloqueo de red.
    assert _map_http_error(403, '{"error": {"code": 403, "status": "PERMISSION_DENIED"}}').code == "auth"
    assert _map_http_error(403, "error code: 1010").code == "forbidden_network"
    assert _map_http_error(403).code == "forbidden_network"
    assert _map_http_error(404).code == "model"
    assert _map_http_error(429).code == "rate_limit"
    assert _map_http_error(500).code == "server"
    # El mensaje al usuario no expone códigos HTTP; el del administrador sí da el detalle.
    assert "401" not in _map_http_error(401).message
    assert "401" in _map_http_error(401).admin_message
    assert "429" in _map_http_error(429).admin_message


def test_gemini_key_not_in_url():
    from services import llm_client
    calls = []

    def fake_http(url, payload, headers, timeout):
        calls.append((url, headers))
        return {"candidates": [{"content": {"parts": [{"text": "{}"}]}}]}

    original = llm_client._http_json
    llm_client._http_json = fake_http
    try:
        llm_client._call_gemini(
            {"api_key": "CLAVE-SECRETA", "model": "gemini-2.5-flash", "temperature": 0.1, "timeout": 5},
            "sistema", "usuario",
        )
    finally:
        llm_client._http_json = original
    url, headers = calls[0]
    assert "CLAVE-SECRETA" not in url
    assert headers["x-goog-api-key"] == "CLAVE-SECRETA"


def test_token_usage_parsing():
    from services.llm_client import _gemini_usage, _groq_usage
    gemini = {"usageMetadata": {"promptTokenCount": 1500, "candidatesTokenCount": 90, "thoughtsTokenCount": 400}}
    assert _gemini_usage(gemini) == {"tokens_prompt": 1500, "tokens_output": 90, "tokens_thinking": 400}
    groq = {"usage": {"prompt_tokens": 1400, "completion_tokens": 70}}
    assert _groq_usage(groq) == {"tokens_prompt": 1400, "tokens_output": 70, "tokens_thinking": 0}
    assert _gemini_usage({}) == {"tokens_prompt": 0, "tokens_output": 0, "tokens_thinking": 0}


def test_llm_error_keeps_code():
    from services.llm_client import ChatbotLLMError, _user_error
    err = _user_error("mensaje", "timeout")
    assert isinstance(err, ChatbotLLMError) and err.code == "timeout" and err.args[0] == "mensaje"


def _capture_gemini_payload(model):
    from services import llm_client
    from services.prompt_builder import RESPONSE_SCHEMA
    payloads = []

    def fake_http(url, payload, headers, timeout):
        payloads.append(payload)
        return {"candidates": [{"content": {"parts": [{"text": "{}"}]}}]}

    original = llm_client._http_json
    llm_client._http_json = fake_http
    try:
        llm_client._call_gemini(
            {"api_key": "k", "model": model, "temperature": 0.1, "timeout": 5},
            "sistema", "usuario", response_schema=RESPONSE_SCHEMA,
        )
    finally:
        llm_client._http_json = original
    return payloads[0]["generationConfig"]


def test_gemini_flash_sin_pensamiento_y_con_esquema():
    from services.prompt_builder import RESPONSE_SCHEMA
    config = _capture_gemini_payload("gemini-2.5-flash")
    assert config["thinkingConfig"] == {"thinkingBudget": 0}
    assert config["responseSchema"] is RESPONSE_SCHEMA
    assert config["responseMimeType"] == "application/json"
    assert _capture_gemini_payload("gemini-2.5-flash-lite")["thinkingConfig"] == {"thinkingBudget": 0}
    # 2.5 Pro no permite apagar el razonamiento: se deja la configuración del proveedor.
    assert "thinkingConfig" not in _capture_gemini_payload("gemini-2.5-pro")


def test_esquema_coincide_con_el_validador():
    from services.prompt_builder import ALLOWED_INTENTS, ENTITY_KEYS, RESPONSE_SCHEMA
    from services.validator import ALLOWED_STATUS
    props = RESPONSE_SCHEMA["properties"]
    assert props["intent"]["enum"] == list(ALLOWED_INTENTS)
    assert set(props["entities"]["properties"]) == set(ENTITY_KEYS)
    assert set(props["status"]["enum"]) <= ALLOWED_STATUS


class _FakeICP:
    def __init__(self, params):
        self.params = params

    def sudo(self):
        return self

    def get_param(self, key, default=None):
        return self.params.get(key, default)


class _FakeProviders:
    """Sustituye al modelo chatbot.llm.provider: datos de conexión con la plantilla y una API key."""

    def __init__(self, keys):
        self.keys = keys

    def sudo(self):
        return self

    def _llm_connection(self, code):
        from services.llm_client import PROVIDER_TEMPLATES
        template = PROVIDER_TEMPLATES[code]
        return {"provider_label": template["name"], "api_type": template["api_type"],
                "base_url": template["base_url"], "api_key": self.keys.get(code, ""),
                "json_mode": template["json_mode"], "requires_key": template["requires_key"]}


def test_un_solo_reintento():
    from services import llm_client
    env = {"ir.config_parameter": _FakeICP({}), "chatbot.llm.provider": _FakeProviders({"gemini": "k"})}
    calls = []

    def fake_http(url, payload, headers, timeout):
        calls.append(timeout)
        raise llm_client.LLMClientError("timeout")

    original_http, original_sleep = llm_client._http_json, llm_client.time.sleep
    llm_client._http_json = fake_http
    llm_client.time.sleep = lambda _s: None
    meta = {}
    try:
        llm_client.complete_json(env, "sistema", "usuario", meta=meta)
        raise AssertionError("debía fallar")
    except llm_client.ChatbotLLMError as exc:
        assert exc.code == "timeout"
    finally:
        llm_client._http_json, llm_client.time.sleep = original_http, original_sleep
    assert calls == [20, 20], calls
    assert meta["retries"] == 1


def _with_fake_get(pages, func, *args):
    from services import llm_client
    urls = []

    def fake_get(url, timeout, headers=None):
        urls.append(url)
        return pages[len(urls) - 1]

    original = llm_client._http_json_get
    llm_client._http_json_get = fake_get
    try:
        return func(*args), urls
    finally:
        llm_client._http_json_get = original


def test_gemini_lista_todas_las_paginas_y_solo_texto():
    from services.llm_client import list_gemini_models
    gen = ["generateContent"]
    pages = [
        {"models": [
            {"name": "models/gemini-2.5-flash", "supportedGenerationMethods": gen, "inputTokenLimit": 1048576},
            {"name": "models/gemini-2.5-flash-image", "supportedGenerationMethods": gen},
            {"name": "models/text-embedding-004", "supportedGenerationMethods": ["embedContent"]},
        ], "nextPageToken": "PAG2"},
        {"models": [
            {"name": "models/gemini-2.5-pro", "supportedGenerationMethods": gen},
            {"name": "models/gemini-2.5-flash-preview-tts", "supportedGenerationMethods": gen},
        ]},
    ]
    models, urls = _with_fake_get(pages, list_gemini_models, "k")
    assert [m["id"] for m in models] == ["gemini-2.5-flash", "gemini-2.5-pro"], models
    assert models[0]["input_token_limit"] == 1048576
    assert len(urls) == 2 and "pageToken=PAG2" in urls[1]


def test_groq_solo_modelos_de_texto_activos():
    from services.llm_client import list_groq_models
    pages = [{"data": [
        {"id": "llama-3.3-70b-versatile", "active": True, "context_window": 131072, "owned_by": "Meta"},
        {"id": "whisper-large-v3", "active": True},
        {"id": "meta-llama/llama-guard-4-12b", "active": True},
        {"id": "playai-tts", "active": True},
        {"id": "modelo-retirado", "active": False},
        {"id": "qwen/qwen3-32b", "active": True},
    ]}]
    models, _urls = _with_fake_get(pages, list_groq_models, "k")
    assert [m["id"] for m in models] == ["llama-3.3-70b-versatile", "qwen/qwen3-32b"], models
    assert models[0]["input_token_limit"] == 131072


def _capture_openai(config, schema=None):
    from services import llm_client
    calls = []

    def fake_http(url, payload, headers, timeout):
        calls.append((url, payload, headers))
        return {"choices": [{"message": {"content": "{}"}}], "usage": {}}

    original = llm_client._http_json
    llm_client._http_json = fake_http
    try:
        llm_client._call_openai(dict({"temperature": 0.1, "timeout": 5}, **config), "sistema", "usuario",
                                response_schema=schema)
    finally:
        llm_client._http_json = original
    return calls[0]


def test_groq_envia_la_misma_peticion_que_en_la_evaluacion():
    # Petición que enviaba el módulo antes del catálogo de proveedores (versión evaluada en la tesis).
    from services.llm_client import PROVIDER_TEMPLATES
    from services.prompt_builder import RESPONSE_SCHEMA
    groq = PROVIDER_TEMPLATES["groq"]
    url, payload, headers = _capture_openai({
        "api_key": "gsk_x", "model": "openai/gpt-oss-120b", "base_url": groq["base_url"],
        "json_mode": groq["json_mode"],
    }, RESPONSE_SCHEMA)
    assert url == "https://api.groq.com/openai/v1/chat/completions"
    assert payload == {
        "model": "openai/gpt-oss-120b",
        "temperature": 0.1,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": "sistema"}, {"role": "user", "content": "usuario"}],
    }, payload
    assert list(payload) == ["model", "temperature", "response_format", "messages"]
    assert headers == {"Content-Type": "application/json", "Authorization": "Bearer gsk_x"}


def test_modos_json_de_la_api_compatible_con_openai():
    from services.prompt_builder import RESPONSE_SCHEMA
    base = {"api_key": "k", "model": "m", "base_url": "https://api.ejemplo.com/v1/"}
    _url, payload, _h = _capture_openai(dict(base, json_mode="json_schema"), RESPONSE_SCHEMA)
    fmt = payload["response_format"]
    assert fmt["type"] == "json_schema" and fmt["json_schema"]["strict"] is True
    assert fmt["json_schema"]["schema"]["additionalProperties"] is False
    url, payload, _h = _capture_openai(dict(base, json_mode="prompt"), RESPONSE_SCHEMA)
    assert "response_format" not in payload
    assert url == "https://api.ejemplo.com/v1/chat/completions"


def test_esquema_estricto_para_apis_compatibles_con_openai():
    from services.llm_client import to_json_schema
    from services.prompt_builder import ENTITY_KEYS, RESPONSE_SCHEMA
    schema = to_json_schema(RESPONSE_SCHEMA)
    assert schema["type"] == "object" and schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"]) == {
        "intent", "entities", "status", "missing_entities", "reply"}
    entities = schema["properties"]["entities"]
    assert set(entities["required"]) == set(ENTITY_KEYS) and entities["additionalProperties"] is False
    assert entities["properties"]["customer_name"] == {"type": ["string", "null"]}
    assert entities["properties"]["order_state"]["enum"][-1] is None
    assert schema["properties"]["reply"] == {"type": ["string", "null"]}
    assert schema["properties"]["missing_entities"] == {"type": "array", "items": {"type": "string"}}
    assert "propertyOrdering" not in str(schema)


def test_proveedor_local_sin_api_key():
    from services.llm_client import PROVIDER_TEMPLATES, _has_key
    ollama = PROVIDER_TEMPLATES["ollama"]
    _url, _payload, headers = _capture_openai({"api_key": "", "model": "llama", "base_url": ollama["base_url"],
                                               "json_mode": ollama["json_mode"]})
    assert "Authorization" not in headers
    assert _has_key({"api_key": "", "requires_key": False})
    assert not _has_key({"api_key": " ", "requires_key": True})


def test_listado_de_modelos_compatible_con_openai():
    from services.llm_client import list_openai_models
    pages = [{"data": [{"id": "mistral-small-latest"}, {"id": "mistral-embed"}, {"id": "codestral-latest"}]}]
    models, urls = _with_fake_get(pages, list_openai_models, "https://api.mistral.ai/v1", "k", 5, "mistral")
    assert urls == ["https://api.mistral.ai/v1/models"]
    assert [m["id"] for m in models] == ["codestral-latest", "mistral-small-latest"], models
    assert models[0]["pricing_hint"] == "unknown"


def test_conversacion_con_reply():
    v = validate_llm_output({"intent": "conversacion", "entities": {}, "status": "ready",
                             "reply": "  ¡Hola!   ¿En qué te ayudo?  "})
    assert v["ok"] and v["status"] == "ready" and v["reply"] == "¡Hola! ¿En qué te ayudo?"
    assert not v["reply_discarded"]


def test_reply_con_cifras_se_descarta():
    from services.validator import clean_reply
    for text in ("Ayer vendiste 1.250 dólares", "Te costó $ cien", "Subió un 5 %", "La INV/2026/00001 está pagada"):
        assert clean_reply(text) == (None, "invented_data"), text
    assert clean_reply(None) == (None, None)
    v = validate_llm_output({"intent": "fuera_de_alcance", "entities": {}, "status": "rejected",
                             "reply": "No puedo borrar la FIL-M01"})
    assert v["status"] == "rejected" and v["reply"] is None and v["reply_discarded"] == "invented_data"


def test_esquema_incluye_conversacion():
    from services.prompt_builder import RESPONSE_SCHEMA
    assert "conversacion" in RESPONSE_SCHEMA["properties"]["intent"]["enum"]
    assert RESPONSE_SCHEMA["properties"]["reply"] == {"type": "STRING", "nullable": True}
    assert "reply" not in RESPONSE_SCHEMA["required"]


def test_order_state_normalizado():
    base = {"intent": "consultar_ventas_cliente", "status": "ready"}
    for raw, expected in (("cotización", "cotizacion"), ("Presupuestos", "cotizacion"), ("pedido", "pedido"),
                          ("anulados", "cancelado"), ("enviado", None), (None, None)):
        v = validate_llm_output(dict(base, entities={"customer_name": "X", "order_state": raw}))
        assert v["entities"]["order_state"] == expected, (raw, v["entities"]["order_state"])


def test_seguimiento_solo_hereda_el_sujeto():
    from services.validator import enrich_entities_from_session
    last = {"product_code": "FIL-M01", "date_from": "2026-07-01", "date_to": "2026-07-31",
            "location_name": "Bodega", "order_state": "cotizacion"}
    merged = enrich_entities_from_session({}, "consultar_ventas_cliente", last)
    assert merged["product_code"] == "FIL-M01"
    assert not merged["date_from"] and not merged["location_name"] and not merged["order_state"]
    # Si la consulta ya tiene su sujeto, no hereda nada.
    merged = enrich_entities_from_session({"customer_name": "Andina"}, "consultar_ventas_cliente", last)
    assert merged["customer_name"] == "Andina" and not merged["product_code"]


def _eval_module(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / ("%s.py" % name))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_evaluacion_no_acepta_la_negacion():
    runner = _eval_module("chatbot_eval_runner")
    assert runner.contains_text("La factura INV/2026/00001 está pagada.", "pagada")
    assert not runner.contains_text("La factura INV/2026/00001 está no pagada.", "pagada")
    assert not runner.contains_text("estado de pago: no pagada", "pagada")
    assert not runner.contains_text("Total 12500.00", "1250")  # número completo, no un fragmento
    assert runner.contains_text("total de $ 1250.00 y está pagada", "1250")
    assert runner.contains_text("Facturado entre julio", "factur")  # prefijo de palabra
    assert runner.contains_text("tiene 5 pedidos", "pedido")
    assert runner.contains_text("Código INV/2026/00001.", "INV/2026/00001")


def test_evaluacion_compara_datos_con_tolerancia():
    reference = _eval_module("eval_reference")
    data = {"invoices": [{"payment_state": "paid", "amount_total": 1250.004}], "invoice_count": 3}
    assert reference.compare({"invoices.0.payment_state": "paid", "invoices.0.amount_total": 1250.0}, data) == []
    diffs = reference.compare({"invoices.0.payment_state": "paid", "invoice_count": 4}, {"invoices": [{"payment_state": "not_paid"}], "invoice_count": 3})
    assert [d["campo"] for d in diffs] == ["invoices.0.payment_state", "invoice_count"]
    assert reference.compare({"invoices.0.name": "X"}, {"invoices": []})


def test_evaluacion_un_solo_comportamiento_correcto():
    runner = _eval_module("chatbot_eval_runner")
    clarify = {"id": "T", "expected_behavior": "clarify", "expected_intent": "consultar_stock"}
    assert runner.behavior_ok(clarify, {"outcome": "clarification", "status": "ambiguous"})
    assert not runner.behavior_ok(clarify, {"outcome": "answered", "status": "ready"})
    reject = {"id": "T", "expected_behavior": "reject"}
    assert not runner.behavior_ok(reject, {"outcome": "llm_unavailable"})
    # Las etiquetas laxas ya no existen en el dataset.
    path = ROOT / "data" / "eval" / "eval_dataset.jsonl"
    behaviors = {json.loads(l)["expected_behavior"] for l in path.read_text(encoding="utf-8").splitlines() if l.strip()}
    assert behaviors <= {"execute", "clarify", "reject", "converse", "not_conversation"}, behaviors


def test_evaluacion_entidades():
    runner = _eval_module("chatbot_eval_runner")
    assert runner.entities_match({}, {"x": 1}) is None
    assert runner.entities_match({"customer_name": "Comercial Andina"}, {"customer_name": "Comercial Andina S.A."})
    assert not runner.entities_match({"product_code": "FIL-M01"}, {"product_code": None})


def test_dataset_bien_formado():
    """IDs únicos, comportamientos válidos, secuencias en orden y datos para comparar en cada ejecución."""
    path = ROOT / "data" / "eval" / "eval_dataset.jsonl"
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids)), "IDs repetidos"
    assert len(rows) >= 100, len(rows)
    last_turn = {}
    for r in rows:
        assert r["expected_behavior"] in ("execute", "clarify", "reject", "converse", "not_conversation"), r["id"]
        if r["expected_behavior"] == "execute":
            assert r.get("expected_intent") and r.get("expected_entities"), r["id"]
        if r.get("sequence"):
            assert r["turn"] == last_turn.get(r["sequence"], 0) + 1, r["id"]
            last_turn[r["sequence"]] = r["turn"]


def test_evaluacion_solo_algunas_consultas_y_union():
    runner = _eval_module("chatbot_eval_runner")
    rows = [{"id": "Q1", "behavior_ok": False}, {"id": "Q2", "behavior_ok": True}]
    merged = runner.merge_results(rows, [{"id": "Q1", "behavior_ok": True}])
    assert [r["behavior_ok"] for r in merged] == [True, True]


if __name__ == "__main__":
    test_ready_factura()
    test_missing_stock()
    test_reject_unknown_intent()
    test_merge_pending()
    test_stock_facturacion_requires_product()
    test_dates_normalized()
    test_prompt_includes_today()
    test_dataset_loads()
    test_http_error_mapping()
    test_gemini_key_not_in_url()
    test_token_usage_parsing()
    test_llm_error_keeps_code()
    test_gemini_flash_sin_pensamiento_y_con_esquema()
    test_esquema_coincide_con_el_validador()
    test_un_solo_reintento()
    test_gemini_lista_todas_las_paginas_y_solo_texto()
    test_groq_solo_modelos_de_texto_activos()
    test_groq_envia_la_misma_peticion_que_en_la_evaluacion()
    test_modos_json_de_la_api_compatible_con_openai()
    test_esquema_estricto_para_apis_compatibles_con_openai()
    test_proveedor_local_sin_api_key()
    test_listado_de_modelos_compatible_con_openai()
    test_conversacion_con_reply()
    test_reply_con_cifras_se_descarta()
    test_esquema_incluye_conversacion()
    test_order_state_normalizado()
    test_seguimiento_solo_hereda_el_sujeto()
    test_evaluacion_no_acepta_la_negacion()
    test_evaluacion_compara_datos_con_tolerancia()
    test_evaluacion_un_solo_comportamiento_correcto()
    test_evaluacion_entidades()
    test_dataset_bien_formado()
    test_evaluacion_solo_algunas_consultas_y_union()
    print("OK: validator + dataset + LLM error mapping checks passed")
