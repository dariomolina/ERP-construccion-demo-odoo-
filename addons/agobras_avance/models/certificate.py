from odoo import api, fields, models


class AgobrasCertificate(models.Model):
    _name = "agobras.certificate"
    _description = "Certificación de avance (Origen: hoja 'certificados')"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    name = fields.Char(required=True, default=lambda self: self.env["ir.sequence"].next_by_code("agobras.certificate") or "Cert")
    date = fields.Date(required=True, default=fields.Date.context_today)
    contractor_id = fields.Many2one("res.partner", string="Contratista")
    progress_line_ids = fields.One2many("agobras.progress", "certification_id")
    amount_certified = fields.Monetary(compute="_compute_amount", store=True)
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id.id)
    state = fields.Selection([("draft", "Borrador"), ("approved", "Aprobado"), ("paid", "Pagado")], default="draft", tracking=True)

    @api.depends("progress_line_ids.percent_of_line", "progress_line_ids.budget_line_id.cost_direct")
    def _compute_amount(self):
        for cert in self:
            total = 0.0
            for pl in cert.progress_line_ids:
                total += (pl.budget_line_id.cost_direct or 0.0) * (pl.percent_of_line or 0.0) / 100.0
            cert.amount_certified = total

    def action_approve(self):
        self.write({"state": "approved"})
        return True

    def action_mark_paid(self):
        self.write({"state": "paid"})
        return True

