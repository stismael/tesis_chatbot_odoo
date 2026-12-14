# -*- coding: utf-8 -*-
import logging

from odoo import api, fields, models, _

from ..services import llm_client

_logger = logging.getLogger(__name__)


class ChatbotLlmModel(models.Model):
    """Catálogo de modelos por proveedor, sincronizado con el listado de cada API."""

    _name = "chatbot.llm.model"
    _description = "Modelo de IA disponible"
    _order = "provider, recommended desc, model_id"
    _rec_name = "model_id"

    # Código del proveedor (chatbot.llm.provider.code): el catálogo admite cualquier proveedor configurado.
    provider = fields.Char(string="Código del proveedor", required=True, index=True)
    provider_name = fields.Char(string="Proveedor", compute="_compute_provider_name")
    model_id = fields.Char(string="ID del modelo", required=True, index=True)
    display_name_api = fields.Char(string="Nombre")
    description = fields.Char(string="Descripción")
    input_token_limit = fields.Integer(string="Límite de tokens de entrada")
    output_token_limit = fields.Integer(string="Límite de tokens de salida")
    available = fields.Boolean(
        string="Disponible", default=True, index=True,
        help="Desmarcado cuando el proveedor ya no lo incluye en su listado.",
    )
    pricing_hint = fields.Selection(
        selection=[
            ("free", "Gratis (estimado)"),
            ("paid", "De pago (estimado)"),
            ("unknown", "Sin dato"),
        ],
        string="Precio",
        default="unknown",
        index=True,
        help="Estimación según la documentación pública del proveedor. "
             "La API no indica si el modelo es gratuito; revise el enlace de precios.",
    )
    recommended = fields.Boolean(string="Recomendado", compute="_compute_recommended", store=True)
    last_seen = fields.Datetime(string="Visto en el listado")

    _sql_constraints = [
        ("provider_model_uniq", "unique(provider, model_id)", "El modelo ya está en el catálogo."),
    ]

    @api.depends("provider", "model_id")
    def _compute_recommended(self):
        for record in self:
            record.recommended = llm_client.default_model_for(record.provider) == record.model_id

    @api.depends("provider")
    def _compute_provider_name(self):
        Provider = self.env["chatbot.llm.provider"].sudo()
        for record in self:
            record.provider_name = Provider._label(record.provider)

    @api.depends("model_id", "recommended", "available")
    def _compute_display_name(self):
        for record in self:
            name = record.model_id or ""
            if record.recommended:
                name += _(" (recomendado)")
            if not record.available:
                name += _(" (no disponible)")
            record.display_name = name

    @api.model
    def _find(self, provider, model_id):
        return self.search([("provider", "=", provider), ("model_id", "=", model_id)], limit=1)

    @api.model
    def _sync_provider(self, provider, models_data):
        """
        Sincroniza el catálogo de un proveedor con su listado, sin borrar:
        agrega los nuevos, actualiza los existentes, marca "no disponible" a los que ya no
        aparecen y reactiva los que vuelven. Retorna los contadores.
        """
        now = fields.Datetime.now()
        existing = {m.model_id: m for m in self.search([("provider", "=", provider)])}
        counts = {"added": 0, "updated": 0, "unavailable": 0, "reactivated": 0}
        seen = set()
        for item in models_data:
            values = {
                "display_name_api": item.get("display_name") or item["id"],
                "description": item.get("description") or False,
                "input_token_limit": item.get("input_token_limit") or 0,
                "output_token_limit": item.get("output_token_limit") or 0,
                "pricing_hint": item.get("pricing_hint") or llm_client.pricing_hint(provider, item["id"]),
                "available": True,
                "last_seen": now,
            }
            seen.add(item["id"])
            record = existing.get(item["id"])
            if record:
                if not record.available:
                    counts["reactivated"] += 1
                else:
                    counts["updated"] += 1
                record.write(values)
            else:
                self.create(dict(values, provider=provider, model_id=item["id"]))
                counts["added"] += 1
        gone = self.browse([m.id for mid, m in existing.items() if mid not in seen and m.available])
        gone.write({"available": False})
        counts["unavailable"] = len(gone)
        self.env["ir.config_parameter"].sudo().set_param(
            "chatbot_assistant.models_synced_%s" % provider, fields.Datetime.to_string(now),
        )
        return counts

    @api.model
    def _replace_retired_models(self):
        """
        Los proveedores retiraron modelos que el módulo recomendaba: Groq, llama-3.3-70b-versatile
        (hasta 18.0.1.12.0), y Google, gemini-2.5-flash para cuentas nuevas (hasta 18.0.1.13.0).
        Si la configuración guardada (principal o respaldo) usa un modelo retirado, se cambia por el
        recomendado actual de su proveedor, y se asegura que este esté en el catálogo.
        Retorna los parámetros cambiados.
        """
        for provider, model in llm_client.DEFAULT_MODELS.items():
            if not self._find(provider, model):
                self.create({"provider": provider, "model_id": model, "display_name_api": model,
                             "pricing_hint": llm_client.pricing_hint(provider, model)})
        icp = self.env["ir.config_parameter"].sudo()
        changed = []
        for prefix in ("chatbot_assistant.", "chatbot_assistant.fallback_"):
            provider = icp.get_param(prefix + "provider")
            if icp.get_param(prefix + "model") in llm_client.RETIRED_MODELS.get(provider, ()):
                icp.set_param(prefix + "model", llm_client.DEFAULT_MODELS[provider])
                changed.append(prefix + "model")
        if changed:
            _logger.warning("Chatbot: modelo retirado reemplazado por el recomendado en %s", ", ".join(changed))
        return changed

    # Compatibilidad con la migración 18.0.1.13.0
    _replace_retired_groq_models = _replace_retired_models

    @api.model
    def _cron_sync_models(self):
        """Actualiza el catálogo de los proveedores configurados (principal y respaldo; tarea semanal)."""
        configs = [llm_client.get_chatbot_config(self.env)]
        fallback = llm_client.get_fallback_config(self.env)
        if fallback["active"]:
            configs.append(fallback)
        done = {}
        for config in configs:
            if not llm_client._has_key(config) or config["provider"] in done:
                continue
            try:
                models_data = llm_client.list_models(config)
            except llm_client.LLMClientError as exc:
                _logger.warning("Chatbot: no se pudo actualizar el catálogo de %s: %s",
                                config["provider"], exc.admin_message)
                continue
            done[config["provider"]] = self._sync_provider(config["provider"], models_data)
        return done or False
