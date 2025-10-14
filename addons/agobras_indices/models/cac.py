from odoo import api, fields, models


class AgobrasIndexCAC(models.Model):
    _name = "agobras.index.cac"
    _description = "Índice CAC (Origen: hoja 'CAC')"
    _order = "period desc"
    _rec_name = "period"

    period = fields.Date(string="Periodo (1ro del mes)", required=True)
    cac_general_value = fields.Float(required=True, help="CAC general (%)")
    variation_cac_general_last_month = fields.Float(help="Variación General mes anterior (%)")
    cac_material_value = fields.Float(required=True, help="CAC para Materiales (%)")
    variation_cac_material_last_month = fields.Float(help="Variación Materiales mes anterior (%)")
    cac_labor_value = fields.Float(required=True, help="CAC para Mano de Obra (%)")
    variation_cac_labor_last_month = fields.Float(help="Variación Mano de Obra mes anterior (%)")

    _sql_constraints = [
        ("agobras_cac_period_uniq", "unique(period)", "Ya existe un índice para el período."),
    ]

    def name_get(self):
        result = []
        for rec in self:
            # Mostrar solo la fecha del período como etiqueta
            label = rec.period and rec.period.strftime("%Y-%m-%d") or "-"
            result.append((rec.id, label))
        return result

    def _compute_display_name(self):
        for rec in self:
            rec.display_name = rec.period and rec.period.strftime("%Y-%m-%d") or "-"

    @api.model
    def _cron_update_cac(self):
        """Stub: actualizar CAC y ajustar presupuestos marcados como ajustables.
        - Obtiene último CAC
        - Crea versiones ajustadas para presupuestos confirmados con líneas que aplican CAC
        """
        latest = self.search([], limit=1)
        if not latest:
            return
        budgets = self.env["agobras.budget"].search([("state", "=", "confirmed")])
        for b in budgets:
            if not b.line_ids.filtered("cac_applies"):
                continue
            new_b = b.copy_as_version("ajustada")
            new_b.line_ids.apply_cac_adjustment(latest.cac_general_value, b.cac_base_value or 1.0)


class AgobrasBudgetLineCAC(models.Model):
    _inherit = "agobras.budget.line"

    period_id = fields.Many2one("agobras.index.cac", string="CAC Período")
    variation_last_month = fields.Float(
        string="Variación último mes (%)",
        compute="_compute_variation_last_month",
        readonly=True,
        help="Muestra la variación del índice CAC del periodo seleccionado según el Tipo de Costo.",
    )
    cac_value = fields.Float(
        string="CAC (%)",
        compute="_compute_cac_value",
        readonly=True,
        help="Valor CAC del período de acuerdo al Tipo de Costo.",
    )

    @api.depends("period_id", "cost_type")
    def _compute_variation_last_month(self):
        for line in self:
            value = 0.0
            period = line.period_id
            if period:
                if line.cost_type == "general":
                    value = period.variation_cac_general_last_month or 0.0
                elif line.cost_type == "materiales":
                    value = period.variation_cac_material_last_month or 0.0
                elif line.cost_type == "mano de obra":
                    value = period.variation_cac_labor_last_month or 0.0
            line.variation_last_month = value

    @api.depends("period_id", "cost_type")
    def _compute_cac_value(self):
        for line in self:
            value = 0.0
            period = line.period_id
            if period:
                if line.cost_type == "general":
                    value = period.cac_general_value or 0.0
                elif line.cost_type == "materiales":
                    value = period.cac_material_value or 0.0
                elif line.cost_type == "mano de obra":
                    value = period.cac_labor_value or 0.0
            line.cac_value = value

    def apply_cac_adjustment(self, cac_value: float, base_value: float):
        """Aplica multiplicador CAC y actualiza factor de la línea."""
        multiplier = cac_value / (base_value or 1.0)
        for line in self:
            line.cac_index_applied = multiplier


class AgobrasBudgetCACWizard(models.TransientModel):
    _name = "agobras.budget.cac.wizard"
    _description = "Recalcular precios por CAC"

    budget_id = fields.Many2one("agobras.budget", required=True)
    period_id = fields.Many2one("agobras.index.cac", string="Período CAC", required=True)

    def action_apply(self):
        self.ensure_one()
        budget = self.budget_id
        period = self.period_id
        # Crear nueva versión ajustada y aplicar factor CAC en líneas
        new_budget = budget.copy_as_version("ajustada")
        new_budget.line_ids.apply_cac_adjustment(period.cac_general_value, budget.cac_base_value or 1.0)
        return {
            "type": "ir.actions.act_window",
            "res_model": "agobras.budget",
            "res_id": new_budget.id,
            "view_mode": "form",
        }

