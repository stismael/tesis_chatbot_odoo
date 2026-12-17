# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError

from ..services import llm_client
from ..services.llm_client import DEFAULT_TIMEOUT, LLMClientError

# Campos que, al cambiar, obligan a probar la conexión antes de guardar. La API key, la URL y el modo
# JSON se configuran en cada proveedor (menú Proveedores de IA), que tiene su propio botón de prueba.
CONNECTION_KEYS = ("provider", "model")
# Errores que indican una configuración que nunca funcionará: impiden guardar aunque el otro modelo responda.
CONFIG_ERROR_CODES = ("auth", "model", "model_not_found", "missing_key", "missing_model")

# El modelo principal y el de respaldo tienen los mismos campos, con distinto prefijo.
SLOTS = {
    "primary": {"field": "chatbot_%s", "param": "chatbot_assistant.%s", "label": ""},
    "fallback": {"field": "chatbot_fallback_%s", "param": "chatbot_assistant.fallback_%s",
                 "label": " del modelo de respaldo"},
}


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    # Sin config_parameter: Odoo borra el parámetro de un booleano en False y, al no existir, el
    # asistente volvía a leerse como activo. Se guarda siempre como "True" / "False".
    chatbot_active = fields.Boolean(string="Chatbot activo", default=True)
    # Proveedores: los configurados en el menú Proveedores de IA (la empresa puede agregar los que quiera).
    chatbot_provider = fields.Selection(
        selection="_chatbot_provider_selection",
        string="Proveedor LLM",
        config_parameter="chatbot_assistant.provider",
        default="gemini",
    )
    chatbot_provider_key_status = fields.Char(compute="_compute_chatbot_key_status")
    chatbot_model = fields.Char(
        string="ID del modelo",
        config_parameter="chatbot_assistant.model",
        default=llm_client.DEFAULT_GEMINI_MODEL,
        help="ID técnico del modelo (ej. gemini-3.1-flash-lite).",
    )
    chatbot_llm_model_id = fields.Many2one(
        "chatbot.llm.model",
        string="Modelo",
        domain="[('provider', '=', chatbot_provider), ('available', '=', True)]",
        help="Modelos de texto disponibles del proveedor elegido. Use 'Actualizar modelos' para "
             "traer el listado vigente.",
    )
    chatbot_catalog_count = fields.Integer(compute="_compute_chatbot_catalog")
    chatbot_models_synced = fields.Char(string="Última actualización", compute="_compute_chatbot_catalog")
    chatbot_model_warning = fields.Char(compute="_compute_chatbot_catalog")
    chatbot_catalog_hint = fields.Char(compute="_compute_chatbot_catalog")
    chatbot_pricing_url = fields.Char(compute="_compute_chatbot_catalog")
    chatbot_last_verified = fields.Char(
        string="Última verificación",
        config_parameter="chatbot_assistant.last_verified",
        readonly=True,
    )
    chatbot_llm_status = fields.Char(string="Estado del proveedor", compute="_compute_chatbot_llm_status")

    # Modelo de respaldo: responde cuando el principal no está disponible.
    chatbot_fallback_active = fields.Boolean(string="Usar modelo de respaldo", default=False)
    chatbot_fallback_provider = fields.Selection(
        selection="_chatbot_provider_selection",
        string="Proveedor de respaldo",
        config_parameter="chatbot_assistant.fallback_provider",
        default="groq",
    )
    chatbot_fallback_provider_key_status = fields.Char(compute="_compute_chatbot_key_status")
    chatbot_fallback_model = fields.Char(
        string="ID del modelo de respaldo",
        config_parameter="chatbot_assistant.fallback_model",
        default=llm_client.DEFAULT_GROQ_MODEL,
    )
    chatbot_fallback_llm_model_id = fields.Many2one(
        "chatbot.llm.model",
        string="Modelo de respaldo",
        domain="[('provider', '=', chatbot_fallback_provider), ('available', '=', True)]",
    )
    chatbot_fallback_catalog_count = fields.Integer(compute="_compute_chatbot_catalog")
    chatbot_fallback_models_synced = fields.Char(string="Última actualización (respaldo)",
                                                 compute="_compute_chatbot_catalog")
    chatbot_fallback_model_warning = fields.Char(compute="_compute_chatbot_catalog")
    chatbot_fallback_catalog_hint = fields.Char(compute="_compute_chatbot_catalog")
    chatbot_fallback_pricing_url = fields.Char(compute="_compute_chatbot_catalog")
    chatbot_fallback_last_verified = fields.Char(
        string="Última verificación (respaldo)",
        config_parameter="chatbot_assistant.fallback_last_verified",
        readonly=True,
    )
    chatbot_fallback_status = fields.Char(string="Uso del respaldo", compute="_compute_chatbot_llm_status")

    chatbot_temperature = fields.Float(
        string="Temperature",
        config_parameter="chatbot_assistant.temperature",
        default=0.1,
    )
    chatbot_timeout = fields.Integer(
        string="Timeout (segundos)",
        config_parameter="chatbot_assistant.timeout",
        default=DEFAULT_TIMEOUT,
        help="Tiempo máximo de espera por intento. Si se agota, se reintenta una vez.",
    )

    chatbot_log_retention_days = fields.Integer(
        string="Conservar auditoría (días)",
        config_parameter="chatbot_assistant.log_retention_days",
        default=0,
        help="Los registros de auditoría más antiguos se borran cada día. 0 = conservar todo.",
    )

    @api.model
    def _chatbot_provider_selection(self):
        providers = self.env["chatbot.llm.provider"].sudo().search([])
        return [(p.code, p.name) for p in providers] or [("gemini", "Google Gemini"), ("groq", "Groq")]

    def _chatbot_provider(self, slot):
        code = self._chatbot_get(slot, "provider") or ("gemini" if slot == "primary" else "groq")
        return code, self.env["chatbot.llm.provider"].sudo().with_context(active_test=False).search(
            [("code", "=", code)], limit=1)

    def _chatbot_label(self, code):
        return self.env["chatbot.llm.provider"].sudo()._label(code)

    def _chatbot_recommended(self, provider):
        """Modelo sugerido al elegir un proveedor: el recomendado de su plantilla o el primero del catálogo."""
        Model = self.env["chatbot.llm.model"]
        recommended = llm_client.default_model_for(provider)
        if recommended:
            return recommended
        return Model.search([("provider", "=", provider), ("available", "=", True)], limit=1).model_id or ""

    @api.depends("chatbot_provider", "chatbot_fallback_provider")
    def _compute_chatbot_key_status(self):
        for record in self:
            for slot in SLOTS:
                code, provider = record._chatbot_provider(slot)
                if not provider:
                    status = _("El proveedor no está configurado.")
                elif provider.requires_key and not provider.has_api_key:
                    status = _("Falta la API Key de %s: agréguela en Proveedores de IA.") % provider.name
                else:
                    status = _("API Key configurada · %(api)s · %(mode)s") % {
                        "api": dict(llm_client.API_TYPES)[provider.api_type],
                        "mode": dict(llm_client.JSON_MODES)[provider.json_mode]
                        if provider.api_type == "openai" else _("esquema JSON de Gemini"),
                    }
                record._chatbot_set(slot, "provider_key_status", status)

    # ------------------------------------------------------------------ utilidades por modelo
    def _chatbot_get(self, slot, name):
        return self[SLOTS[slot]["field"] % name]

    def _chatbot_set(self, slot, name, value):
        self[SLOTS[slot]["field"] % name] = value

    def _chatbot_saved(self, slot, resolve_key=False):
        """Configuración guardada del modelo (sin reutilizar la key del principal, salvo resolve_key)."""
        if slot == "primary":
            return llm_client.get_chatbot_config(self.env)
        return llm_client.get_fallback_config(self.env, resolve_key=resolve_key)

    @api.model
    def get_values(self):
        res = super().get_values()
        res["chatbot_active"] = llm_client.get_chatbot_config(self.env)["active"]
        res["chatbot_fallback_active"] = llm_client.get_fallback_config(self.env)["active"]
        Model = self.env["chatbot.llm.model"]
        res["chatbot_llm_model_id"] = Model._find(
            res.get("chatbot_provider") or "gemini", res.get("chatbot_model")).id
        res["chatbot_fallback_llm_model_id"] = Model._find(
            res.get("chatbot_fallback_provider") or "groq", res.get("chatbot_fallback_model")).id
        return res

    @api.depends("chatbot_provider", "chatbot_model", "chatbot_fallback_provider", "chatbot_fallback_model")
    def _compute_chatbot_catalog(self):
        Model = self.env["chatbot.llm.model"]
        ICP = self.env["ir.config_parameter"].sudo()
        for record in self:
            for slot in SLOTS:
                provider = record._chatbot_get(slot, "provider") or ("gemini" if slot == "primary" else "groq")
                count = Model.search_count([("provider", "=", provider), ("available", "=", True)])
                record._chatbot_set(slot, "catalog_count", count)
                record._chatbot_set(slot, "models_synced",
                                    ICP.get_param("chatbot_assistant.models_synced_%s" % provider) or _("Nunca"))
                record._chatbot_set(slot, "pricing_url", record._chatbot_provider(slot)[1].pricing_url or False)
                label = record._chatbot_label(provider)
                current = Model._find(provider, record._chatbot_get(slot, "model"))
                record._chatbot_set(slot, "model_warning", (
                    _("El modelo configurado ya no está disponible en %s. Elige otro.") % label
                    if current and not current.available else False
                ))
                # Tras instalar solo hay 1 modelo semilla por proveedor; hace falta sincronizar.
                record._chatbot_set(slot, "catalog_hint", _(
                    "Solo hay %(count)s modelo(s) de %(provider)s en el catálogo. "
                    "Pulse «Actualizar modelos» (no hace falta Guardar antes)."
                ) % {"count": count, "provider": label} if count <= 1 else False)

    def _compute_chatbot_llm_status(self):
        Log = self.env["chatbot.query.log"].sudo()
        failure = Log.search([("outcome", "in", ("llm_unavailable", "llm_bad_output"))], limit=1)
        success = Log.search([("outcome", "not in", ("llm_unavailable", "llm_bad_output", False))], limit=1)
        if not failure:
            status = _("Sin fallas registradas.")
        else:
            code = dict(Log._fields["error_code"]._description_selection(self.env)).get(failure.error_code, "")
            status = _("Última falla: %(date)s · %(code)s · %(model)s") % {
                "date": self._chatbot_format_datetime(failure.create_date),
                "code": code or _("Otro"),
                "model": failure.llm_model or "-",
            }
            if success and success.create_date > failure.create_date:
                status += _(" (desde entonces respondió bien)")
        used = Log.search([("fallback_used", "=", True)], limit=1)
        if used:
            week = fields.Datetime.subtract(fields.Datetime.now(), days=7)
            fallback_status = _("Respondió %(count)s consulta(s) en los últimos 7 días; la última el %(date)s.") % {
                "count": Log.search_count([("fallback_used", "=", True), ("create_date", ">=", week)]),
                "date": self._chatbot_format_datetime(used.create_date),
            }
        else:
            fallback_status = _("Todavía no ha tenido que responder.")
        for record in self:
            record.chatbot_llm_status = status
            record.chatbot_fallback_status = fallback_status

    def _chatbot_format_datetime(self, value):
        return fields.Datetime.context_timestamp(self, value).strftime("%Y-%m-%d %H:%M")

    @api.onchange("chatbot_llm_model_id")
    def _onchange_chatbot_llm_model_id(self):
        if self.chatbot_llm_model_id:
            self.chatbot_model = self.chatbot_llm_model_id.model_id

    @api.onchange("chatbot_fallback_llm_model_id")
    def _onchange_chatbot_fallback_llm_model_id(self):
        if self.chatbot_fallback_llm_model_id:
            self.chatbot_fallback_model = self.chatbot_fallback_llm_model_id.model_id

    # ------------------------------------------------------------------ configuración en uso
    def _chatbot_runtime_config(self, check_format=True, slot="primary"):
        """Configuración del formulario: proveedor y modelo elegidos, con los datos de conexión del proveedor."""
        self.ensure_one()
        default_provider = "gemini" if slot == "primary" else "groq"
        provider = self._chatbot_get(slot, "provider") or default_provider
        model = (self._chatbot_get(slot, "model") or llm_client.default_model_for(provider)).strip()
        selected = self._chatbot_get(slot, "llm_model_id")
        if selected and selected.provider == provider:
            # El desplegable manda: el campo de texto solo se sincroniza con el onchange del formulario.
            model = selected.model_id
        return {
            **llm_client.provider_connection(self.env, provider),
            "provider": provider,
            "model": model,
            "temperature": self.chatbot_temperature if self.chatbot_temperature is not None else 0.1,
            "timeout": self.chatbot_timeout or DEFAULT_TIMEOUT,
        }

    def _chatbot_check_key(self, config, label=""):
        if not llm_client._has_key(config):
            raise UserError(_(
                "Falta la API Key de %(provider)s%(label)s. Agréguela en Chatbot → Configuración → Proveedores de IA."
            ) % {"provider": config.get("provider_label") or config["provider"], "label": label})

    # ------------------------------------------------------------------ botones
    def _chatbot_sync_models(self, slot):
        """Trae el listado vigente del proveedor elegido y sincroniza el catálogo."""
        self.ensure_one()
        config = self._chatbot_runtime_config(slot=slot)
        self._chatbot_check_key(config)
        try:
            models_data = llm_client.list_models(config)
        except LLMClientError as exc:
            raise UserError(exc.admin_message or exc.message) from exc
        counts = self.env["chatbot.llm.model"].sudo()._sync_provider(config["provider"], models_data)
        message = _(
            "%(provider)s: %(total)s modelos de texto. Nuevos: %(added)s · actualizados: %(updated)s · "
            "reactivados: %(reactivated)s · no disponibles: %(unavailable)s."
        ) % dict(counts, provider=config["provider_label"], total=len(models_data))
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Catálogo de modelos actualizado"),
                "message": message,
                "type": "success",
                "sticky": False,
            },
        }

    def _chatbot_test_connection(self, slot):
        self.ensure_one()
        config = self._chatbot_runtime_config(slot=slot)
        self._chatbot_check_key(config)
        try:
            result = llm_client.test_connection(config)
        except LLMClientError as exc:
            raise UserError(exc.admin_message or exc.message) from exc

        # Solo se actualiza el formulario: la configuración del chat cambia al pulsar Guardar.
        self._chatbot_set(slot, "last_verified", _("Conexión verificada el %(date)s con %(model)s") % {
            "date": self._chatbot_format_datetime(fields.Datetime.now()),
            "model": result["model"],
        })
        info = _(
            "✓ Conexión exitosa · %(provider)s · %(model)s · %(latency)s ms"
        ) % {
            "provider": result["provider"],
            "model": result["model"],
            "latency": result["latency_ms"],
        }
        self.env["ir.config_parameter"].sudo().set_param(
            SLOTS[slot]["param"] % "last_test_info",
            info,
        )
        # Notificación (sin wizard): evita que Ajustes dispare "Unsaved changes" / recarga.
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Prueba de conexión%s") % SLOTS[slot]["label"],
                "message": info,
                "type": "success",
                "sticky": False,
            },
        }

    def action_chatbot_sync_models(self):
        return self._chatbot_sync_models("primary")

    def action_chatbot_test_connection(self):
        return self._chatbot_test_connection("primary")

    def action_chatbot_fallback_sync_models(self):
        return self._chatbot_sync_models("fallback")

    def action_chatbot_fallback_test_connection(self):
        return self._chatbot_test_connection("fallback")

    # ------------------------------------------------------------------ cambio de proveedor
    def _chatbot_apply_provider_change(self, slot):
        """
        Al cambiar a otro proveedor se propone su modelo recomendado (o el primero de su catálogo).
        Si el proveedor es el guardado (al abrir Ajustes, Odoo ejecuta este onchange, o al volver al
        proveedor original), se muestra el modelo guardado en lugar de reemplazarlo.
        """
        provider = self._chatbot_get(slot, "provider") or ("gemini" if slot == "primary" else "groq")
        saved = self._chatbot_saved(slot)
        Model = self.env["chatbot.llm.model"]
        if provider == saved["provider"]:
            self._chatbot_set(slot, "model", saved["model"])
            self._chatbot_set(slot, "llm_model_id", Model._find(provider, saved["model"]))
            return
        model = self._chatbot_recommended(provider)
        self._chatbot_set(slot, "model", model)
        self._chatbot_set(slot, "llm_model_id", Model._find(provider, model))
        self._chatbot_set(slot, "last_verified", False)

    @api.onchange("chatbot_provider")
    def _onchange_chatbot_provider(self):
        self._chatbot_apply_provider_change("primary")

    @api.onchange("chatbot_fallback_provider")
    def _onchange_chatbot_fallback_provider(self):
        self._chatbot_apply_provider_change("fallback")

    # ------------------------------------------------------------------ guardar
    def set_values(self):
        """
        Si cambió el proveedor, la API key o el modelo (del principal o del respaldo), prueba la
        conexión antes de guardar. Basta con que responda uno de los dos modelos: un fallo pasajero
        (tiempo agotado, servicio caído, cuota agotada) no impide guardar si el otro funciona, pero un
        error de configuración (clave inválida, modelo inexistente) siempre lo impide.
        """
        for record in self:
            for slot in SLOTS:
                selected = record._chatbot_get(slot, "llm_model_id")
                if selected:
                    record._chatbot_set(slot, "model", selected.model_id)
            record._chatbot_check_connections()
        super().set_values()
        icp = self.env["ir.config_parameter"].sudo()
        icp.set_param("chatbot_assistant.active", "True" if self[:1].chatbot_active else "False")
        icp.set_param("chatbot_assistant.fallback_active", "True" if self[:1].chatbot_fallback_active else "False")

    def _chatbot_slot_enabled(self, slot):
        if slot == "primary":
            return self.chatbot_active
        # Con el asistente apagado no se prueba nada, tampoco el respaldo.
        return self.chatbot_active and self.chatbot_fallback_active

    def _chatbot_check_connections(self):
        self.ensure_one()
        pending = {}
        for slot in SLOTS:
            config = self._chatbot_prepare_check(slot)
            if config:
                pending[slot] = config
        results = {slot: self._chatbot_try_connection(slot, config) for slot, config in pending.items()}
        failed = [slot for slot, result in results.items() if result is not True]
        if not failed:
            return
        # Un modelo cambiado no respondió por un fallo pasajero: se comprueba si el otro funciona.
        for slot in SLOTS:
            if slot not in results and self._chatbot_slot_enabled(slot):
                config = self._chatbot_runtime_config(check_format=False, slot=slot)
                results[slot] = self._chatbot_try_connection(slot, config, raise_config=False, mark=False)
        exc = results[failed[0]]
        if not any(result is True for result in results.values()):
            raise UserError(_(
                "No se guardó la configuración: ningún modelo respondió a la prueba de conexión.\n%s"
            ) % (exc.admin_message or exc.message))
        for slot in failed:
            self._chatbot_set(slot, "last_verified", _(
                "No se pudo verificar el %(date)s (%(detail)s). Se guardó porque el otro modelo respondió."
            ) % {"date": self._chatbot_format_datetime(fields.Datetime.now()),
                 "detail": results[slot].admin_message or results[slot].message})

    def _chatbot_prepare_check(self, slot):
        """Valida el modelo y retorna su configuración si hay que probar la conexión (None si no)."""
        enabled = self._chatbot_slot_enabled(slot)
        newly_enabled = slot == "fallback" and enabled and not llm_client.get_fallback_config(self.env)["active"]
        saved = self._chatbot_saved(slot, resolve_key=True)
        config = self._chatbot_runtime_config(check_format=False, slot=slot)
        if not enabled or (not newly_enabled and all(saved[key] == config[key] for key in CONNECTION_KEYS)):
            # Desactivar o cambiar solo otros datos no requiere conexión con el proveedor
            # (ni revisar el formato de la API key).
            return None
        label = SLOTS[slot]["label"]
        if slot == "fallback":
            primary = self._chatbot_runtime_config(check_format=False)
            if (primary["provider"], primary["model"]) == (config["provider"], config["model"]):
                raise UserError(_(
                    "El modelo de respaldo es el mismo que el principal (%s). Elija otro modelo o, mejor, "
                    "otro proveedor, para que una caída del principal no afecte también al respaldo."
                ) % config["model"])
        provider_label = config["provider_label"]
        Model = self.env["chatbot.llm.model"]
        if not Model._find(config["provider"], config["model"]) and Model.search_count([
            ("provider", "!=", config["provider"]), ("model_id", "=", config["model"]),
        ]):
            raise UserError(_("El modelo '%(model)s' no pertenece a %(provider)s.") % {
                "model": config["model"], "provider": provider_label,
            })
        if not llm_client._has_key(config):
            raise UserError(_(
                "No se guardó la configuración: falta la API Key de %(provider)s%(label)s. "
                "Agréguela en Chatbot → Configuración → Proveedores de IA."
            ) % {"provider": provider_label, "label": label})
        return config

    def action_chatbot_open_providers(self):
        return self.env["ir.actions.act_window"]._for_xml_id("chatbot_assistant.action_chatbot_llm_provider")

    def _chatbot_try_connection(self, slot, config, raise_config=True, mark=True):
        """
        Prueba la conexión. Retorna True si responde y el error si es un fallo pasajero.
        Un error de configuración (clave inválida, modelo inexistente) impide guardar.
        """
        try:
            result = llm_client.test_connection(config)
        except LLMClientError as exc:
            if raise_config and exc.code in CONFIG_ERROR_CODES:
                raise UserError(
                    _("No se guardó la configuración: la prueba de conexión%(label)s falló.\n%(detail)s") % {
                        "label": SLOTS[slot]["label"], "detail": exc.admin_message or exc.message,
                    }
                ) from exc
            return exc
        if mark:
            self._chatbot_set(slot, "last_verified", _("Conexión verificada el %(date)s con %(model)s") % {
                "date": self._chatbot_format_datetime(fields.Datetime.now()),
                "model": result["model"],
            })
        return True
