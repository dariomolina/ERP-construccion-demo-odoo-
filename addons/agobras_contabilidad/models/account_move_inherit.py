from odoo import api, fields, models


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    budget_line_id = fields.Many2one("agobras.budget.line", string="Línea Presupuesto")
    certificate_id = fields.Many2one("agobras.certificate", string="Certificado")


class AccountMove(models.Model):
    _inherit = "account.move"

    def action_post(self):
        res = super().action_post()
        # Placeholder: aquí se podría actualizar AC en EVM
        return res

