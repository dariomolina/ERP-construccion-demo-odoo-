from odoo import api, fields, models


class AgobrasBudget(models.Model):
    _name = "agobras.budget"
    _description = "Presupuesto de obra (Origen: hoja 'presupuesto')"

    name = fields.Char(required=True)
    project_id = fields.Many2one("project.project", string="Proyecto", index=True)
    version = fields.Selection(
        [
            ("inicial", "Inicial"),
            ("ajustada", "Ajustada"),
            ("ejecutada", "Ejecutada"),
        ],
        default="inicial",
    )
    date_start = fields.Date()
    date_end = fields.Date()
    state = fields.Selection(
        [("draft", "Borrador"), ("confirmed", "Confirmado"), ("adjusted", "Ajustado"), ("executed", "Ejecutado")],
        default="draft",
    )

    currency_id = fields.Many2one(
        "res.currency", default=lambda self: self.env.company.currency_id.id
    )

    line_ids = fields.One2many("agobras.budget.line", "budget_id")

    total_material = fields.Monetary(compute="_compute_totals", store=True)
    total_labour = fields.Monetary(compute="_compute_totals", store=True)
    total_indirect = fields.Monetary(compute="_compute_totals", store=True)
    total_taxes = fields.Monetary(compute="_compute_totals", store=True)
    total = fields.Monetary(compute="_compute_totals", store=True)

    cac_base_value = fields.Float(string="CAC base", help="Valor CAC de referencia para el presupuesto")
    x_extra = fields.Json(string="Datos extra")

    @api.depends("line_ids.cost_material", "line_ids.cost_labour", "line_ids.cost_indirect", "line_ids.taxes", "line_ids.cost_total")
    def _compute_totals(self):
        for budget in self:
            material = sum(budget.line_ids.mapped("cost_material"))
            labour = sum(budget.line_ids.mapped("cost_labour"))
            indirect = sum(budget.line_ids.mapped("cost_indirect"))
            taxes = sum(budget.line_ids.mapped("taxes"))
            total = sum(budget.line_ids.mapped("cost_total"))
            budget.total_material = material
            budget.total_labour = labour
            budget.total_indirect = indirect
            budget.total_taxes = taxes
            budget.total = total

    def action_set_confirmed(self):
        self.write({"state": "confirmed"})
        return True

    def copy_as_version(self, new_version):
        """Crea una copia del presupuesto con la versión indicada, preservando históricos.
        """
        self.ensure_one()
        new = self.copy({
            "name": f"{self.name} - {new_version.upper()}",
            "version": new_version,
            "state": "adjusted" if new_version == "ajustada" else self.state,
        })
        return new

