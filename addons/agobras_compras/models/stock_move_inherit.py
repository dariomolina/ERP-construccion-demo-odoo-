from odoo import fields, models


class StockMove(models.Model):
    _inherit = "stock.move"

    budget_line_id = fields.Many2one("agobras.budget.line", string="Línea de Presupuesto")

