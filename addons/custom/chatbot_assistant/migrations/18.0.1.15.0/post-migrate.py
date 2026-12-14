# -*- coding: utf-8 -*-
from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """
    Sprint 10: los proveedores de IA pasan a ser registros configurables. Se crean Gemini y Groq y sus
    API keys pasan de los parámetros de Ajustes (principal y respaldo) a su proveedor.
    """
    env = api.Environment(cr, SUPERUSER_ID, {})
    env["chatbot.llm.provider"]._ensure_default_providers()
    env["chatbot.llm.provider"]._migrate_keys_from_settings()
