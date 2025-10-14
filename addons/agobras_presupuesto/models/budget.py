from odoo import api, fields, models


class AgobrasBudget(models.Model):
    _name = "agobras.budget"
    _description = "Presupuesto de obra (Origen: hoja 'presupuesto')"

    name = fields.Char(required=True)
    project_id = fields.Many2one("project.project", string="Proyecto", index=True)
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

    cac_base_value = fields.Float(string="CAC base", help="Valor CAC de referencia para el presupuesto")
    x_extra = fields.Json(string="Datos extra")

    # Campos de totales removidos: se simplifica el modelo para centrar la UI en período CAC y tipo de costo.

    def action_set_confirmed(self):
        self.write({"state": "confirmed"})
        return True

    def copy_as_version(self, new_version):
        """Crea una copia del presupuesto con la versión indicada, preservando históricos.
        """
        self.ensure_one()
        new = self.copy({
            "name": f"{self.name} - {new_version.upper()}",
            "state": "adjusted" if new_version == "ajustada" else self.state,
        })
        return new

