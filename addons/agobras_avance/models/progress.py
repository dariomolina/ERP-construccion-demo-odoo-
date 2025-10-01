from odoo import api, fields, models


class AgobrasProgress(models.Model):
    _name = "agobras.progress"
    _description = "Avance de obra (Origen: hoja 'AvanceJO')"
    _order = "date desc, id desc"

    date = fields.Date(required=True, default=fields.Date.context_today)
    rubro_id = fields.Many2one("agobras.rubro", string="Rubro")
    budget_line_id = fields.Many2one("agobras.budget.line", string="Línea presupuesto", required=True)
    plant = fields.Char()
    qty_executed = fields.Float(required=True)
    unit = fields.Char()
    percent_of_line = fields.Float(compute="_compute_percent", store=True)
    certified = fields.Boolean(default=False)
    certification_id = fields.Many2one("agobras.certificate")
    notes = fields.Text()
    image_ids = fields.Many2many("ir.attachment", string="Evidencias")
    user_id = fields.Many2one("res.users", default=lambda self: self.env.user)

    @api.depends("qty_executed", "budget_line_id.qty_estimated")
    def _compute_percent(self):
        for rec in self:
            denom = rec.budget_line_id.qty_estimated or 0.0
            rec.percent_of_line = (rec.qty_executed / denom * 100.0) if denom else 0.0

