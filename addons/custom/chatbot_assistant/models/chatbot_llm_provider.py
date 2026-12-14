# -*- coding: utf-8 -*-
import logging
import re
import urllib.parse

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..services import llm_client
from ..services.llm_client import API_TYPES, JSON_MODES, PROVIDER_TEMPLATES, LLMClientError

_logger = logging.getLogger(__name__)

TEMPLATES = [(code, template["name"]) for code, template in PROVIDER_TEMPLATES.items()]
# Hosts para los que se admite http (modelos locales o en la misma red de Docker).
LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1", "host.docker.internal")
KEY_GROUPS = "base.group_system,chatbot_assistant.group_chatbot_manager"


class ChatbotLlmProvider(models.Model):
    """
    Proveedor de IA configurable desde Odoo: la empresa puede registrar varios (Gemini, Groq, OpenAI,
    Mistral, DeepSeek, OpenRouter, un modelo local con Ollama u otro compatible con OpenAI) y elegir en
    Ajustes cuál responde y cuál actúa como respaldo, sin modificar el código.
    """

    _name = "chatbot.llm.provider"
    _description = "Proveedor de IA"
    _order = "sequence, name"

    name = fields.Char(string="Nombre", required=True)
    code = fields.Char(
        string="Código", required=True, index=True, copy=False,
        help="Identificador técnico (minúsculas, sin espacios). Se usa en el catálogo de modelos y en la "
             "auditoría; no se puede cambiar una vez creado.",
    )
    sequence = fields.Integer(string="Orden", default=10)
    active = fields.Boolean(default=True)
    template = fields.Selection(
        TEMPLATES, string="Plantilla", required=True, default="custom",
        help="Completa la URL, el tipo de API y el modo JSON con los datos de la documentación del proveedor.",
    )
    api_type = fields.Selection(API_TYPES, string="Tipo de API", required=True, default="openai")
    base_url = fields.Char(
        string="URL de la API",
        help="URL base de la API. En las compatibles con OpenAI, el módulo usa {URL}/chat/completions para "
             "consultar y {URL}/models para listar los modelos.",
    )
    api_key = fields.Char(string="API Key", groups=KEY_GROUPS, copy=False)
    has_api_key = fields.Boolean(string="Tiene API Key", compute="_compute_has_api_key")
    requires_key = fields.Boolean(
        string="Requiere API Key", default=True,
        help="Desmarque solo para modelos locales que no piden clave, como Ollama.",
    )
    json_mode = fields.Selection(
        JSON_MODES, string="Modo JSON", required=True, default="json_object",
        help="Cómo se pide la respuesta en JSON. Esquema estricto: garantiza la estructura (si el modelo lo "
             "admite). Modo JSON: garantiza un JSON válido. Solo instrucción: para modelos sin modo JSON. "
             "En todos los casos el validador del módulo revisa la respuesta.",
    )
    pricing_url = fields.Char(string="Precios")
    docs_url = fields.Char(string="Documentación")
    model_count = fields.Integer(string="Modelos", compute="_compute_model_count")
    models_synced = fields.Char(string="Catálogo actualizado", compute="_compute_model_count")
    usage = fields.Char(string="Uso en Ajustes", compute="_compute_usage")

    _sql_constraints = [
        ("code_uniq", "unique(code)", "Ya existe un proveedor con ese código."),
    ]

    # ------------------------------------------------------------------ cómputos
    @api.depends("api_key")
    def _compute_has_api_key(self):
        for record in self:
            record.has_api_key = bool(record.sudo().api_key)

    def _compute_model_count(self):
        Model = self.env["chatbot.llm.model"].sudo()
        ICP = self.env["ir.config_parameter"].sudo()
        for record in self:
            record.model_count = Model.search_count([("provider", "=", record.code), ("available", "=", True)])
            record.models_synced = ICP.get_param("chatbot_assistant.models_synced_%s" % record.code) or _("Nunca")

    def _configured_slots(self):
        """Usos del proveedor en Ajustes: principal y/o respaldo activo."""
        self.ensure_one()
        icp = self.env["ir.config_parameter"].sudo()
        slots = []
        if icp.get_param("chatbot_assistant.provider", "gemini") == self.code:
            slots.append(_("principal"))
        fallback_active = str(icp.get_param("chatbot_assistant.fallback_active", "False")).lower() == "true"
        if fallback_active and icp.get_param("chatbot_assistant.fallback_provider", "groq") == self.code:
            slots.append(_("de respaldo"))
        return slots

    def _compute_usage(self):
        for record in self:
            slots = record._configured_slots() if record.code else []
            record.usage = _("Modelo %s") % _(" y ").join(slots) if slots else False

    # ------------------------------------------------------------------ plantilla y validaciones
    @api.onchange("template")
    def _onchange_template(self):
        template = PROVIDER_TEMPLATES.get(self.template)
        if not template:
            return
        self.api_type = template["api_type"]
        self.base_url = template["base_url"]
        self.json_mode = template["json_mode"]
        self.requires_key = template["requires_key"]
        self.pricing_url = template.get("pricing_url") or False
        self.docs_url = template.get("docs_url") or False
        if self.template != "custom":
            self.name = template["name"]
            if not self.code:
                self.code = self._unique_code(self.template)

    @api.onchange("name")
    def _onchange_name(self):
        if self.name and not self.code and not self._origin.id:
            self.code = self._unique_code(self.name)

    def _unique_code(self, text):
        base = re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_") or "proveedor"
        code, n = base, 2
        while self.with_context(active_test=False).search_count([("code", "=", code), ("id", "!=", self._origin.id or 0)]):
            code, n = "%s_%s" % (base, n), n + 1
        return code

    @api.constrains("code")
    def _check_code(self):
        for record in self:
            if not re.fullmatch(r"[a-z0-9_]+", record.code or ""):
                raise ValidationError(_("El código solo puede tener minúsculas, números y guiones bajos."))

    @api.constrains("base_url", "api_type")
    def _check_base_url(self):
        for record in self:
            if record.api_type != "openai":
                continue
            url = (record.base_url or "").strip()
            parsed = urllib.parse.urlparse(url)
            if parsed.scheme not in ("http", "https") or not parsed.hostname:
                raise ValidationError(_("Indique la URL de la API del proveedor %s (https://…).") % record.name)
            # La API key viaja en la petición: solo se admite http para modelos en el mismo servidor o red.
            local = parsed.hostname in LOCAL_HOSTS or "." not in parsed.hostname
            if parsed.scheme == "http" and not local:
                raise ValidationError(_(
                    "La URL de %s debe usar https: la API Key viajaría sin cifrar. Solo se admite http para "
                    "modelos locales (localhost o un servicio de la misma red)."
                ) % record.name)

    @api.constrains("api_key", "template")
    def _check_api_key_format(self):
        """Avisa si la key parece de otro proveedor (Gemini empieza por AIza y Groq por gsk_)."""
        for record in self.sudo():
            key = (record.api_key or "").strip()
            if not key:
                continue
            if record.template == "groq" and key.startswith("AIza"):
                raise ValidationError(_(
                    "Esa API Key parece de Google Gemini (empieza por AIza), pero el proveedor es Groq. "
                    "Cree una clave en console.groq.com (empieza por gsk_) y péguela de nuevo."
                ))
            if record.template == "gemini" and key.startswith("gsk_"):
                raise ValidationError(_(
                    "Esa API Key parece de Groq (empieza por gsk_), pero el proveedor es Google Gemini. "
                    "Use una clave de Google AI Studio."
                ))
            if record.template == "groq" and not key.startswith("gsk_"):
                raise ValidationError(_(
                    "La API Key de Groq suele empezar por gsk_. Vuelva a pegarla completa (sin espacios)."
                ))

    def write(self, vals):
        if "code" in vals and any(record.code != vals["code"] for record in self):
            raise UserError(_("El código de un proveedor no se puede cambiar: créelo de nuevo."))
        if vals.get("active") is False:
            self._check_not_in_use(_("archivar"))
        return super().write(vals)

    def unlink(self):
        self._check_not_in_use(_("eliminar"))
        self.env["chatbot.llm.model"].sudo().search([("provider", "in", self.mapped("code"))]).unlink()
        return super().unlink()

    def _check_not_in_use(self, action):
        for record in self:
            if record._configured_slots():
                raise UserError(_(
                    "No se puede %(action)s %(name)s: está elegido en Ajustes como modelo %(slots)s. "
                    "Elija otro proveedor en Ajustes primero."
                ) % {"action": action, "name": record.name, "slots": _(" y ").join(record._configured_slots())})

    # ------------------------------------------------------------------ datos iniciales y migración
    @api.model
    def _ensure_default_providers(self):
        """Crea Gemini y Groq si faltan (al actualizar desde una versión sin proveedores configurables)."""
        created = self.browse()
        for code in ("gemini", "groq"):
            if self.with_context(active_test=False).search_count([("code", "=", code)]):
                continue
            template = PROVIDER_TEMPLATES[code]
            provider = self.create({
                "name": template["name"], "code": code, "template": code, "api_type": template["api_type"],
                "base_url": template["base_url"], "json_mode": template["json_mode"],
                "requires_key": template["requires_key"], "pricing_url": template.get("pricing_url"),
                "docs_url": template.get("docs_url"), "sequence": 1 if code == "gemini" else 2,
            })
            self.env["ir.model.data"].sudo().create({
                "module": "chatbot_assistant", "name": "llm_provider_%s" % code, "model": self._name,
                "res_id": provider.id, "noupdate": True,
            })
            created |= provider
        return created

    @api.model
    def _migrate_keys_from_settings(self):
        """Mueve las API keys guardadas en Ajustes (principal y respaldo) a su proveedor y las borra de ahí."""
        icp = self.env["ir.config_parameter"].sudo()
        moved = []
        for prefix, default in (("chatbot_assistant.", "gemini"), ("chatbot_assistant.fallback_", "groq")):
            key = (icp.get_param(prefix + "api_key") or "").strip()
            provider = self.sudo().with_context(active_test=False).search(
                [("code", "=", icp.get_param(prefix + "provider") or default)], limit=1)
            if key and provider and not provider.api_key:
                try:
                    with self.env.cr.savepoint():
                        provider.api_key = key
                    moved.append(provider.code)
                except ValidationError as exc:
                    # Se deja el parámetro para no perder la clave; el administrador la revisa.
                    _logger.warning("Chatbot: no se movió la API key de %s (%s); revísela en "
                                    "Proveedores de IA.", provider.name, exc)
                    continue
            icp.search([("key", "=", prefix + "api_key")]).unlink()
        return moved

    # ------------------------------------------------------------------ conexión
    @api.model
    def _llm_connection(self, code):
        """Datos de conexión que usa el cliente LLM (incluye la API key: solo con sudo)."""
        provider = self.sudo().with_context(active_test=False).search([("code", "=", code)], limit=1)
        if not provider:
            return None
        return {
            "provider_label": provider.name,
            "api_type": provider.api_type,
            "base_url": (provider.base_url or "").strip(),
            "api_key": (provider.api_key or "").strip(),
            "json_mode": provider.json_mode,
            "requires_key": provider.requires_key,
        }

    @api.model
    def _label(self, code):
        provider = self.with_context(active_test=False).search([("code", "=", code)], limit=1)
        return provider.name or (PROVIDER_TEMPLATES.get(code) or {}).get("name") or code

    def _connection_config(self, model=None):
        self.ensure_one()
        config = dict(self._llm_connection(self.code), provider=self.code, temperature=0.0,
                      timeout=llm_client.DEFAULT_TIMEOUT)
        config["model"] = model or self._test_model()
        return config

    def _test_model(self):
        """Modelo para la prueba: el elegido en Ajustes con este proveedor, el recomendado o el primero."""
        icp = self.env["ir.config_parameter"].sudo()
        for prefix in ("chatbot_assistant.", "chatbot_assistant.fallback_"):
            if icp.get_param(prefix + "provider") == self.code and icp.get_param(prefix + "model"):
                return icp.get_param(prefix + "model")
        Model = self.env["chatbot.llm.model"].sudo()
        recommended = llm_client.default_model_for(self.template)
        if recommended and Model._find(self.code, recommended):
            return recommended
        first = Model.search([("provider", "=", self.code), ("available", "=", True)], limit=1)
        return first.model_id or recommended

    def action_sync_models(self):
        self.ensure_one()
        try:
            models_data = llm_client.list_models(self._connection_config())
        except LLMClientError as exc:
            raise UserError(exc.admin_message or exc.message) from exc
        counts = self.env["chatbot.llm.model"].sudo()._sync_provider(self.code, models_data)
        return self._notify(_("Catálogo de modelos actualizado"), _(
            "%(provider)s: %(total)s modelos de texto. Nuevos: %(added)s · actualizados: %(updated)s · "
            "reactivados: %(reactivated)s · no disponibles: %(unavailable)s."
        ) % dict(counts, provider=self.name, total=len(models_data)))

    def action_test_connection(self):
        self.ensure_one()
        config = self._connection_config()
        if not config["model"]:
            raise UserError(_("Pulse primero «Actualizar modelos» para traer los modelos de %s.") % self.name)
        try:
            result = llm_client.test_connection(config)
        except LLMClientError as exc:
            raise UserError(exc.admin_message or exc.message) from exc
        return self._notify(_("Prueba de conexión"), _("✓ Conexión exitosa · %(provider)s · %(model)s · %(latency)s ms") % {
            "provider": result["provider"], "model": result["model"], "latency": result["latency_ms"],
        })

    def _notify(self, title, message):
        # soft_reload: el formulario muestra el número de modelos y la fecha del catálogo actualizados.
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {"title": title, "message": message, "type": "success", "sticky": False,
                       "next": {"type": "ir.actions.client", "tag": "soft_reload"}},
        }
