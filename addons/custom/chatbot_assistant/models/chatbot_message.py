# -*- coding: utf-8 -*-
from odoo import fields, models


class ChatbotMessage(models.Model):
    _name = "chatbot.message"
    _description = "Mensaje del asistente conversacional"
    _order = "id asc"

    session_id = fields.Many2one(
        "chatbot.session",
        string="Sesión",
        required=True,
        ondelete="cascade",
        index=True,
    )
    role = fields.Selection(
        selection=[
            ("user", "Usuario"),
            ("assistant", "Asistente"),
            ("system", "Sistema"),
        ],
        string="Rol",
        required=True,
        default="user",
    )
    body = fields.Text(string="Mensaje", required=True)
    intent = fields.Char(string="Intención")
    status = fields.Char(string="Estado")
