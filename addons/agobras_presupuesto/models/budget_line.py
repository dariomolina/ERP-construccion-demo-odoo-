from odoo import api, fields, models


class AgobrasBudgetLine(models.Model):
    _name = "agobras.budget.line"
    _description = "Línea de Presupuesto (Origen: hoja 'presupuesto')"
    _order = "id"

    budget_id = fields.Many2one("agobras.budget", required=True, ondelete="cascade")
    rubro_id = fields.Many2one("agobras.rubro", string="Rubro")

    cost_type = fields.Selection(
        [
            ("materiales", "MATERIALES"),
            ("mano de obra", "MANO DE OBRA"),
            ("general", "GENERAL"),
        ],
        default="materiales",
        string="Tipo de Costo",
    )


    def name_get(self):
        result = []
        for rec in self:
            rubro_name = rec.rubro_id.display_name if rec.rubro_id else ""
            cost_label = rec.cost_type or ""
            name = f"{rubro_name} [{cost_label}]"
            result.append((rec.id, name))
        return result

