# -*- coding: utf-8 -*-
"""Sprint 10: proveedores de IA configurables (catálogo de proveedores)."""
import json
from unittest.mock import patch

from odoo.exceptions import UserError, ValidationError
from odoo.tests import Form, tagged

from ..services import llm_client
from .common import ChatbotCase
from .test_model_selection import LIST_MODELS, TEST_CONNECTION, connection_ok, model_item
from .test_orchestrator_security import llm_output

LLM = "odoo.addons.chatbot_assistant.services.llm_client."


@tagged("post_install", "-at_install", "chatbot_assistant")
class TestProviders(ChatbotCase):

    def setUp(self):
        super().setUp()
        self.ICP = self.env["ir.config_parameter"].sudo()
        for key, value in (("provider", "gemini"), ("model", "gemini-3.1-flash-lite"), ("active", "True"),
                           ("fallback_active", "False")):
            self.ICP.set_param("chatbot_assistant." + key, value)
        self.Provider = self.env["chatbot.llm.provider"]
        self.gemini = self.env.ref("chatbot_assistant.llm_provider_gemini")
        self.groq = self.env.ref("chatbot_assistant.llm_provider_groq")
        self.gemini.api_key = "AIzaPRINCIPAL"
        self.groq.api_key = "gsk_RESPALDO"

    def _new_provider(self, template, **values):
        form = Form(self.Provider)
        form.template = template
        for key, value in values.items():
            setattr(form, key, value)
        return form.save()

    def _save(self, values, connection=connection_ok):
        settings = self.env["res.config.settings"].create(values)
        with patch(TEST_CONNECTION, side_effect=connection) as mocked:
            settings.execute()
        return mocked

    # Plantillas ---------------------------------------------------------------

    def test_la_plantilla_completa_la_conexion(self):
        mistral = self._new_provider("mistral", api_key="clave-mistral")
        self.assertEqual((mistral.name, mistral.code), ("Mistral AI", "mistral"))
        self.assertEqual((mistral.api_type, mistral.base_url, mistral.json_mode),
                         ("openai", "https://api.mistral.ai/v1", "json_schema"))
        deepseek = self._new_provider("deepseek", api_key="clave-deepseek")
        self.assertEqual(deepseek.json_mode, "json_object", "DeepSeek documenta solo el modo JSON")
        ollama = self._new_provider("ollama")
        self.assertFalse(ollama.requires_key, "Ollama local no pide API key")
        self.assertEqual(ollama.base_url, "http://localhost:11434/v1")
        # Una segunda cuenta del mismo proveedor recibe otro código.
        self.assertEqual(self._new_provider("mistral", api_key="otra").code, "mistral_2")

    def test_proveedor_personalizado(self):
        custom = self._new_provider("custom", name="IA de la empresa", base_url="https://ia.empresa.com/v1",
                                    api_key="clave")
        self.assertEqual(custom.code, "ia_de_la_empresa")
        self.assertEqual(custom.api_type, "openai")

    def test_la_url_debe_usar_https_salvo_modelos_locales(self):
        with self.assertRaisesRegex(ValidationError, "debe usar https"):
            self._new_provider("custom", name="Inseguro", base_url="http://ia.ejemplo.com/v1", api_key="k")
        self._new_provider("custom", name="Local", base_url="http://127.0.0.1:8000/v1", api_key="k")
        self._new_provider("custom", name="Docker", base_url="http://ollama:11434/v1", requires_key=False)
        with self.assertRaisesRegex(ValidationError, "Indique la URL"):
            self._new_provider("custom", name="Sin URL", base_url="ia.ejemplo.com", api_key="k")

    def test_el_codigo_no_se_puede_cambiar(self):
        with self.assertRaisesRegex(UserError, "no se puede cambiar"):
            self.groq.code = "otro"

    # Ajustes ------------------------------------------------------------------

    def test_ajustes_ofrecen_los_proveedores_configurados(self):
        self._new_provider("openai", api_key="sk-prueba")
        options = dict(self.env["res.config.settings"]._chatbot_provider_selection())
        self.assertEqual(options["openai"], "OpenAI")
        self.assertIn("gemini", options)
        self.assertIn("groq", options)

    def test_elegir_un_proveedor_nuevo_como_principal_y_groq_de_respaldo(self):
        openai = self._new_provider("openai", api_key="sk-prueba")
        with patch(LIST_MODELS, return_value=[model_item("gpt-5-mini"), model_item("gpt-5")]):
            openai.action_sync_models()
        model = self.env["chatbot.llm.model"]._find("openai", "gpt-5-mini")
        self.assertTrue(model)
        self.assertEqual(model.provider_name, "OpenAI")
        settings = self.env["res.config.settings"].new({"chatbot_provider": "openai"})
        settings._onchange_chatbot_provider()
        self.assertTrue(settings.chatbot_model, "propone un modelo del catálogo del proveedor")

        mocked = self._save({
            "chatbot_provider": "openai", "chatbot_llm_model_id": model.id,
            "chatbot_fallback_active": True, "chatbot_fallback_provider": "groq",
            "chatbot_fallback_llm_model_id": self.env.ref("chatbot_assistant.llm_model_groq_gpt_oss_120b").id,
        })
        tested = {call.args[0]["provider"]: call.args[0] for call in mocked.call_args_list}
        self.assertEqual(tested["openai"]["base_url"], "https://api.openai.com/v1")
        self.assertEqual(tested["openai"]["api_key"], "sk-prueba")
        self.assertEqual(tested["openai"]["json_mode"], "json_schema")
        self.assertEqual(self.ICP.get_param("chatbot_assistant.provider"), "openai")
        self.assertEqual(self.ICP.get_param("chatbot_assistant.model"), "gpt-5-mini")
        self.assertEqual(openai.usage, "Modelo principal")

        # El chat usa el proveedor nuevo con la API compatible con OpenAI y el esquema estricto.
        output = json.dumps(llm_output("consultar_stock", product_code="TST-001"))
        session = self.env["chatbot.session"].create({"name": "openai"})
        with patch(LLM + "_http_json", return_value={"choices": [{"message": {"content": output}}]}) as http:
            result = self.env["chatbot.orchestrator"].evaluate_query("stock del TST-001", session=session)
        url, payload, headers = http.call_args.args[:3]
        self.assertEqual(url, "https://api.openai.com/v1/chat/completions")
        self.assertEqual(headers["Authorization"], "Bearer sk-prueba")
        self.assertEqual(payload["model"], "gpt-5-mini")
        self.assertEqual(payload["response_format"]["type"], "json_schema")
        log = self.env["chatbot.query.log"].browse(result["log_id"])
        self.assertEqual((log.outcome, log.llm_provider, log.llm_model), ("answered", "openai", "gpt-5-mini"))

    def test_estado_de_la_clave_en_ajustes(self):
        self.gemini.api_key = False
        settings = self.env["res.config.settings"].create({})
        self.assertIn("Falta la API Key de Google Gemini", settings.chatbot_provider_key_status)
        self.gemini.api_key = "AIzaPRINCIPAL"
        settings = self.env["res.config.settings"].create({})
        self.assertIn("API Key configurada · API de Google Gemini", settings.chatbot_provider_key_status)

    def test_no_se_puede_eliminar_ni_archivar_un_proveedor_en_uso(self):
        with self.assertRaisesRegex(UserError, "está elegido en Ajustes como modelo principal"):
            self.gemini.unlink()
        with self.assertRaisesRegex(UserError, "No se puede archivar"):
            self.gemini.active = False
        mistral = self._new_provider("mistral", api_key="k")
        self.env["chatbot.llm.model"]._sync_provider("mistral", [model_item("mistral-small-latest")])
        mistral.unlink()
        self.assertFalse(self.env["chatbot.llm.model"]._find("mistral", "mistral-small-latest"),
                         "al eliminar un proveedor se borra su catálogo")

    def test_botones_del_proveedor(self):
        with patch(LIST_MODELS, return_value=[model_item("openai/gpt-oss-120b"), model_item("qwen/qwen3.8-27b")]):
            action = self.groq.action_sync_models()
        self.assertIn("Groq: 2 modelos", action["params"]["message"])
        self.assertEqual(self.groq.model_count, 2)
        with patch(TEST_CONNECTION, side_effect=connection_ok) as mocked:
            action = self.groq.action_test_connection()
        self.assertEqual(action["params"]["type"], "success")
        self.assertEqual(mocked.call_args.args[0]["model"], "openai/gpt-oss-120b")
        self.assertEqual(mocked.call_args.args[0]["api_key"], "gsk_RESPALDO")

    # Migración ----------------------------------------------------------------

    def test_migracion_mueve_las_claves_de_ajustes_a_los_proveedores(self):
        self.gemini.api_key = False
        self.groq.api_key = False
        for key, value in (("api_key", "AIzaGUARDADA"), ("fallback_provider", "groq"),
                           ("fallback_api_key", "gsk_GUARDADA")):
            self.ICP.set_param("chatbot_assistant." + key, value)
        self.assertEqual(self.Provider._migrate_keys_from_settings(), ["gemini", "groq"])
        self.assertEqual((self.gemini.api_key, self.groq.api_key), ("AIzaGUARDADA", "gsk_GUARDADA"))
        self.assertFalse(self.ICP.get_param("chatbot_assistant.api_key"))
        self.assertFalse(self.ICP.get_param("chatbot_assistant.fallback_api_key"))
        self.assertEqual(llm_client.get_chatbot_config(self.env)["api_key"], "AIzaGUARDADA")

    def test_migracion_crea_los_proveedores_si_faltan(self):
        self.groq.unlink()
        created = self.Provider._ensure_default_providers()
        self.assertEqual(created.mapped("code"), ["groq"])
        self.assertEqual(self.env.ref("chatbot_assistant.llm_provider_groq"), created)
        self.assertEqual(created.base_url, "https://api.groq.com/openai/v1")
        self.assertFalse(self.Provider._ensure_default_providers())

    def test_groq_y_gemini_conservan_la_configuracion_evaluada(self):
        """La evaluación de la tesis se hizo con Groq en modo JSON y Gemini con su esquema."""
        config = llm_client.get_chatbot_config(self.env)
        self.assertEqual((config["api_type"], config["provider"]), ("gemini", "gemini"))
        self.ICP.set_param("chatbot_assistant.fallback_provider", "groq")
        fallback = llm_client.get_fallback_config(self.env)
        self.assertEqual((fallback["api_type"], fallback["base_url"], fallback["json_mode"]),
                         ("openai", "https://api.groq.com/openai/v1", "json_object"))
